import argparse
from pathlib import Path
from email import policy
from email.parser import BytesParser
from bs4 import BeautifulSoup
from urllib.parse import urlparse
from collections import Counter

parser = argparse.ArgumentParser()
parser.add_argument("input_path", type=Path, help="Path of file")
links = []
args = parser.parse_args()

with open(args.input_path, "rb") as file:
    msg = BytesParser(policy=policy.default).parse(file)
print(msg['from'])
print(msg['to'])
print(msg['subject'])

for part in msg.walk():
    content_type = part.get_content_type()
    filename = part.get_filename()
    if filename:
        print(filename, content_type)
    elif content_type == "text/plain":
        print(part.get_content())
    elif content_type == "text/html":
        soup = BeautifulSoup(part.get_content(), "html.parser")
        html_text = soup.get_text(separator="\n", strip = True)
        print(html_text)
        for link in soup.find_all("a", href=True):
            print(f" {link.get_text(strip=True)}: {link['href']}")
            links.append(link["href"])

parsed_links = [urlparse(u) for u in links]
domain = Counter(p.hostname for p in parsed_links if p.hostname)
print(domain)