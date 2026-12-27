from fastapi import FastAPI, Request, Response
import httpx

app = FastAPI()

PYPI_SIMPLE = "https://pypi.org" + "/simple/"
PYPI_FILES = "https://pythonhosted.org" + "/"

@app.api_route("/simple/{path:path}", methods=["GET", "HEAD"])
async def proxy_simple(path: str, request: Request):
    url = f"{PYPI_SIMPLE}{path}"
    async with httpx.AsyncClient(follow_redirects=True, timeout=30.0) as client:
        resp = await client.request(request.method, url)
        content = resp.content
        if b"files.pythonhosted.org" in content:
            host = request.headers.get("host", "")
            scheme = request.headers.get("x-forwarded-proto", "https")
            content = content.replace(
                b"https://pythonhosted.org",
                f"{scheme}://{host}/files/".encode()
            )
        headers = {k: v for k, v in resp.headers.items() if k.lower() not in ("content-length", "content-encoding", "transfer-encoding")}
        return Response(content=content, status_code=resp.status_code, headers=headers)

@app.api_route("/files/{path:path}", methods=["GET", "HEAD"])
async def proxy_files(path: str, request: Request):
    url = f"{PYPI_FILES}{path}"
    async with httpx.AsyncClient(follow_redirects=True, timeout=60.0) as client:
        resp = await client.request(request.method, url)
        headers = {k: v for k, v in resp.headers.items() if k.lower() not in ("content-length", "content-encoding", "transfer-encoding")}
        return Response(content=resp.content, status_code=resp.status_code, headers=headers)

@app.api_route("/heal", methods=["GET", "HEAD"])
def health_check():
    return {"status": "alive"}

@app.get("/")
def root():
    return {"status": "SkyOS PyPI Mirror is running"}
