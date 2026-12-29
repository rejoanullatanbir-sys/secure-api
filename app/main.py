from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from .database import get_db
from .models import User, Product, Order
from .schemas import (UserCreate, UserOut, OrderCreate, OrderUpdate,
                      OrderOut, ProductOut, Status)
from .auth import (hash_password, verify_password, create_token,
                   get_current_user, require_admin)

app = FastAPI(title="Secure Orders API")

@app.post("/register", response_model=UserOut, status_code=201)
def register(data: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(409, "Email already registered")
    user = User(email=data.email, full_name=data.full_name,
                hashed_password=hash_password(data.password), role="customer")
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

@app.post("/token")
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == form.username).first()
    if not user or not verify_password(form.password, user.hashed_password):
        raise HTTPException(401, "Wrong email or password",
                            headers={"WWW-Authenticate": "Bearer"})
    return {"access_token": create_token(user.id), "token_type": "bearer"}

@app.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user

def get_own_order(order_id: int, db: Session, user: User) -> Order:
    order = db.get(Order, order_id)
    if order is None:
        raise HTTPException(404, "Order not found")
    if order.user_id != user.id and user.role != "admin":
        raise HTTPException(403, "Not your order")
    return order

@app.post("/orders", response_model=OrderOut, status_code=201)
def create_order(data: OrderCreate, db: Session = Depends(get_db),
                 user: User = Depends(get_current_user)):
    if db.get(Product, data.product_id) is None:
        raise HTTPException(400, "Product does not exist")
    order = Order(user_id=user.id, product_id=data.product_id, quantity=data.quantity)
    db.add(order)
    db.commit()
    db.refresh(order)
    return order

@app.get("/orders", response_model=list[OrderOut])
def list_orders(skip: int = Query(0, ge=0), limit: int = Query(10, ge=1, le=100),
                status: Status | None = None, product_id: int | None = None,
                db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    query = db.query(Order)
    if user.role != "admin":
        query = query.filter(Order.user_id == user.id)
    if status is not None:
        query = query.filter(Order.status == status)
    if product_id is not None:
        query = query.filter(Order.product_id == product_id)
    return query.order_by(Order.id).offset(skip).limit(limit).all()

@app.get("/orders/{id}", response_model=OrderOut)
def get_order(id: int, db: Session = Depends(get_db),
              user: User = Depends(get_current_user)):
    return get_own_order(id, db, user)

@app.patch("/orders/{id}", response_model=OrderOut)
def update_order(id: int, data: OrderUpdate, db: Session = Depends(get_db),
                 user: User = Depends(get_current_user)):
    order = get_own_order(id, db, user)
    for key, value in data.model_dump(exclude_unset=True, exclude_none=True).items():
        setattr(order, key, value)
    db.commit()
    db.refresh(order)
    return order

@app.delete("/orders/{id}", status_code=204)
def delete_order(id: int, db: Session = Depends(get_db),
                 admin: User = Depends(require_admin)):
    order = db.get(Order, id)
    if order is None:
        raise HTTPException(404, "Order not found")
    db.delete(order)
    db.commit()

@app.get("/products", response_model=list[ProductOut])
def list_products(db: Session = Depends(get_db),
                  user: User = Depends(get_current_user)):
    return db.query(Product).order_by(Product.id).all()

@app.get("/products/{id}", response_model=ProductOut)
def get_product(id: int, db: Session = Depends(get_db),
                user: User = Depends(get_current_user)):
    product = db.get(Product, id)
    if product is None:
        raise HTTPException(404, "Product not found")
    return product
