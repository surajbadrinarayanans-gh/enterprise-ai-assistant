from fastapi import FastAPI

app = FastAPI()


@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/health")
async def healthz():
    return {"status": "ok"}


def main():
    print("Hello from enterprise-ai-app!")


if __name__ == "__main__":
    main()
