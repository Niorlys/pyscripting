import asyncio
import random
from httpx import AsyncClient, Timeout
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


URLS = ["http://www.mifonoma.com:8091"]
REQUEST_DELAY = (2, 5)  # pause between requests


async def visit_url(url: str, proxy: str):
    ua = UserAgent().random
    headers = {"User-Agent": ua}
    try:
        async with AsyncClient(proxy=f"http://{proxy}", verify=False, timeout=Timeout(10)) as client:
            resp = await client.get(url, headers=headers)
            print(f"[{proxy}] {url} -> {resp.status_code}")
            return resp.status_code
    except Exception as e:
        print(f"[{proxy}] Error in {url}: {e}")
        return None

async def task_sem(sem: asyncio.Semaphore, url: str, proxies: list):
    async with sem:
        proxy = random.choice(proxies)
        await visit_url(url, proxy)
        await asyncio.sleep(random.uniform(*REQUEST_DELAY))

async def main(visit_number: int = 100):
    proxies = load_proxies_from_source(FREE_PROXY_SOURCE)
    if not proxies:
        print("There are not proxies")
        return

    # Limit concurrent connections so we don't open too many streams locally
    sem = asyncio.Semaphore(10)

    tasks = []
    for url in URLS:
        for _ in range(visit_number):
            tasks.append(task_sem(sem, url, proxies))

    print(f"Starting {visit_number} simulated visits for {len(URLS)} URLs (Total requests: {visit_number * len(URLS)})...")
    await asyncio.gather(*tasks)

if __name__ == "__main__":
    asyncio.run(main())