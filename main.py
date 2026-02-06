import asyncio
import time

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class CalculateRequest(BaseModel):
    numbers: list[float]
    delays: list[float]


class ResultItem(BaseModel):
    number: float
    square: float
    delay: float
    time: float


class CalculateResponse(BaseModel):
    results: list[ResultItem]
    total_time: float
    parallel_faster_than_sequential: bool

async def compute_square(number: float, delay: float) -> ResultItem:
    start = time.perf_counter()
    await asyncio.sleep(delay)
    elapsed = round(time.perf_counter() - start, 2)
    return ResultItem(
        number=number,
        square=number ** 2,
        delay=delay,
        time=elapsed,
    )

@app.post("/calculate/", response_model=CalculateResponse)
async def calculate(request: CalculateRequest):
    start = time.perf_counter()
    tasks = [
        compute_square(num, delay)
        for num, delay in zip(request.numbers, request.delays)
    ]
    results = await asyncio.gather(*tasks)
    total_time = round(time.perf_counter() - start, 2)

    sequential_time = sum(r.time for r in results)

    return CalculateResponse(
        results=list(results),
        total_time=total_time,
        parallel_faster_than_sequential=total_time < sequential_time,
    )