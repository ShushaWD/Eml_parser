import argparse
from pathlib import Path
from email import policy
from email.parser import BytesParser
from email.message import EmailMessage
from bs4 import BeautifulSoup
from urllib.parse import urlparse
from collections import Counter


def header_mail(msg: EmailMessage) -> dict[str, str | None]:
    return {
        "From": msg["from"],
        "To": msg["to"],
        "Subject": msg["subject"]
    }

def parse_plain(part: EmailMessage):
    return part.get_content()

def parse_html(soup: BeautifulSoup):
    return soup.get_text(separator="\n", strip = True)

def count_domains(links: list[str]):    
    parsed_links = [urlparse(u) for u in links]
    return Counter(p.hostname for p in parsed_links if p.hostname)

def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("input_path", type=Path, help="Path of file")
    parser.add_argument("-H", "--header", action="store_true", help="from, to, subject")
    parser.add_argument("-p", "--plain", action="store_true")
    parser.add_argument("--html", action="store_true")
    parser.add_argument("-d", "--domains", action="store_true")
    parser.add_argument("-a", "--attachments", action="store_true")
    return parser.parse_args()
    
def main():
    args = parse_args()
    links: list[str] = []
    attachments: list[tuple[str,str]] = []
    with open(args.input_path, "rb") as file:
        msg = BytesParser(policy=policy.default).parse(file)
    if args.header:
        headers = header_mail(msg)
        for key, value in headers.items():
            print(key, value)
    for part in msg.walk():
        content_type = part.get_content_type()
        filename = part.get_filename()
        if filename:
            attachments.append((filename, content_type))
        elif content_type == "text/plain" and args.plain:
            print(parse_plain(part))
            print()
        elif content_type == "text/html":
            soup = BeautifulSoup(part.get_content(), "html.parser")
            if args.html:
                print(parse_html(soup))
                print()
            if args.domains:
                for link in soup.find_all("a", href=True):
                    links.append(link["href"])
    if args.attachments:
        if attachments: 
            for name, ctype in attachments:
                print(name, ctype)
        else:
            print("None")
        print()
    if args.domains:
        domain_counts = count_domains(links)
        for domain, count in domain_counts.most_common():
            print(domain, " ", count)
main()