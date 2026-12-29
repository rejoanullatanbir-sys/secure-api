# Secure Orders API

A REST API built with FastAPI, PostgreSQL, SQLAlchemy and JWT.
Users manage their own orders; only admins can delete.

## Setup

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    createdb coursedb
    psql -d coursedb -f schema.sql
    psql -d coursedb -f seed.sql

Create app/.env with your own values:

    DATABASE_URL=postgresql://USERNAME@localhost:5432/coursedb
    SECRET_KEY=a_long_random_string

Change the port if your PostgreSQL uses a different one.

## Run

    fastapi dev app/main.py

API docs: http://127.0.0.1:8000/docs

## Demo

With the server running, in a second terminal:

    python demo.py
