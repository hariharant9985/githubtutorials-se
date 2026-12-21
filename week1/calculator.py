from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Simple Calculator API")


class CalculationRequest(BaseModel):
    a: float
    b: float
    operation: str  # "add", "subtract", "multiply", "divide"


@app.get("/")
def read_root():
    return {"message": "Welcome to the Calculator API. Visit /docs to test the endpoints."}


@app.get("/add")
def add(a: float, b: float):
    return {"operation": "add", "a": a, "b": b, "result": a + b}


@app.get("/subtract")
def subtract(a: float, b: float):
    return {"operation": "subtract", "a": a, "b": b, "result": a - b}


@app.get("/multiply")
def multiply(a: float, b: float):
    return {"operation": "multiply", "a": a, "b": b, "result": a * b}


@app.get("/divide")
def divide(a: float, b: float):
    if b == 0:
        raise HTTPException(status_code=400, detail="Cannot divide by zero.")
    return {"operation": "divide", "a": a, "b": b, "result": a / b}


@app.post("/calculate")
def calculate(req: CalculationRequest):
    op = req.operation.lower()
    if op == "add":
        result = req.a + req.b
    elif op == "subtract":
        result = req.a - req.b
    elif op == "multiply":
        result = req.a * req.b
    elif op == "divide":
        if req.b == 0:
            raise HTTPException(status_code=400, detail="Cannot divide by zero.")
        result = req.a / req.b
    else:
        raise HTTPException(
            status_code=400,
            detail="Invalid operation. Choose from: add, subtract, multiply, divide.",
        )
    return {"operation": op, "a": req.a, "b": req.b, "result": result}