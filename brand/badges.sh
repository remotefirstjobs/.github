#!/bin/sh
# Local copies of the shields.io badge row; READMEs link the live URLs that badges/urls.txt lists.
set -eu
cd "$(dirname "$0")"
S="style=flat-square&labelColor=0F1215"
LOGO="logo=$(python3 -c 'import sys,urllib.parse;print(urllib.parse.quote(open(sys.argv[1]).read().strip(), safe=""))' badges/logo-datauri.txt)"
get() { curl -fsS -o "badges/$1.svg" "$2" && echo "$1 $2" >> badges/urls.txt; }
: > badges/urls.txt
get site     "https://img.shields.io/badge/remotefirstjobs.com-E9003E?$S&$LOGO"
get api-free "https://img.shields.io/badge/API-free%2C%20no%20key-135BF9?$S"
get api-json "https://img.shields.io/badge/format-JSON-135BF9?$S"
get api-docs "https://img.shields.io/badge/docs-%2Fjobs--api-135BF9?$S"
get rss-free "https://img.shields.io/badge/RSS-free-B84A00?$S&logo=rss&logoColor=white"
get rss-feeds "https://img.shields.io/badge/feeds-per%20category-B84A00?$S"
get rss-docs "https://img.shields.io/badge/docs-%2Frss-B84A00?$S"
get mcp-npm-static "https://img.shields.io/badge/npm-%40remotefirstjobs%2Fmcp-7F21FE?$S&logo=npm&logoColor=white"
get mcp-mcp  "https://img.shields.io/badge/MCP-server-7F21FE?$S&logo=modelcontextprotocol&logoColor=white"
get mcp-node "https://img.shields.io/badge/node-%E2%89%A522-7F21FE?$S&logo=nodedotjs&logoColor=white"
get mcp-license-static "https://img.shields.io/badge/license-MIT-7F21FE?$S"
# After npm publish and repo creation, the dynamic forms (same style):
echo "mcp-npm-dynamic https://img.shields.io/npm/v/@remotefirstjobs/mcp?$S&color=7F21FE&logo=npm&logoColor=white" >> badges/urls.txt
echo "mcp-license-dynamic https://img.shields.io/github/license/remotefirstjobs/remote-jobs-mcp?$S&color=7F21FE" >> badges/urls.txt
echo "mcp-ci-dynamic https://img.shields.io/github/actions/workflow/status/remotefirstjobs/remote-jobs-mcp/ci.yml?branch=main&$S&label=CI" >> badges/urls.txt
