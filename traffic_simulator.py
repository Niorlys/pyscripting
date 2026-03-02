import asyncio
import random
from httpx import AsyncClient, Limits, Timeout, Proxy
from fake_useragent import UserAgent
import requests

FREE_PROXY_SOURCE = url_lista = "https://cdn.jsdelivr.net/gh/proxifly/free-proxy-list@main/proxies/protocols/http/data.txt"
def load_proxies_from_source(url: str):
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            proxies = response.text.strip().split('\n')
            return [p for p in proxies if p]  # Filtra líneas vacías
    except Exception as e:
        print(f"Error al descargar lista: {e}")
    return []


URLS = ["https//:www.mifonoma:8091.com"]
REQUEST_DELAY = (2, 5)  # pause between requests


async def visit_url(client: AsyncClient, url: str, proxy: str):
    ua = UserAgent().random
    headers = {"User-Agent": ua}
    try:
        resp = await client.get(url, headers=headers, proxy=f"http://{proxy}", timeout=10) # type: ignore
        print(f"[{proxy}] {url} -> {resp.status_code}")
        return resp.status_code
    except Exception as e:
        print(f"[{proxy}] Error in {url}: {e}")
        return None

async def task_sem(sem: asyncio.Semaphore, client: AsyncClient, url: str, proxies: list):
    async with sem:
        proxy = random.choice(proxies)
        await visit_url(client, url, proxy)
        await asyncio.sleep(random.uniform(*REQUEST_DELAY))

async def main(visit_number:int = 5):
    proxies = load_proxies_from_source(FREE_PROXY_SOURCE)
    if not proxies:
        print("There are not proxies")
        return

    # we should avoid saturating the system or raising fraud flags
    limites = Limits(max_keepalive_connections=10, max_connections=50)

    async with AsyncClient(limits=limites, timeout=Timeout(10)) as client:
        # This is to limit the number of concurrent tasks
        sem = asyncio.Semaphore(10)

        tasks = []
        for url in URLS:
            for _ in range(visit_number):
                tasks.append(task_sem(sem, client, url, proxies))

        await asyncio.gather(*tasks)

if __name__ == "__main__":
    asyncio.run(main())