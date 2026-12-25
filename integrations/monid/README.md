# AIpersona for Monid

**Status — staged for review.** The patch targets the panel API in this branch.
The existing hosted v1 endpoints implement a seeded demonstration. Keep the
connector out of the public catalog until both deployed v2 routes pass
verification. The patch does not publish anything.

| Tool | Request | Result |
| --- | --- | --- |
| `aipersona#v2/markets` | `GET /v2/markets` | Country, currency and loaded panel size, plus available categories |
| `aipersona#v2/price-test` | `POST /v2/price-test` | Interested count and budget fit at each price, compared with the lowest price |

The proposal assumes free, unauthenticated access. Monid requires an auth
hook, so the connector passes through the original request and sends no
credentials. Confirm access terms, rate limits and billing before release.
A future paid model or a key requirement needs a matching connector change.

## Reproduce the local comparison

Start [the v2 API](../../docs/API.md#start-the-api) in one terminal. From
the AIpersona root, run the following in another.

```sh
python3 integrations/monid/verify.py http://127.0.0.1:8000
```

This verifies the actual countries and counts, the India price comparison,
order independence, default thresholds and rejection of a currency mismatch.
It exits with a failure if the older demo answers instead.

## Review the patch offline

The [connector patch](aipersona.patch) applies to
[Monid at fb1d468](https://github.com/monid-ai/monid/tree/fb1d468956c7d117c28e389d6ee7595677024569).
It includes a consumer research category, provider, two endpoints, schemas,
fixtures, tests, the updated ID lock and OpenSpec notes. Use Deno 2.x. The
initial dependency download requires network access.

```sh
patch="$PWD/integrations/monid/aipersona.patch"
git clone https://github.com/monid-ai/monid.git ../monid-review
cd ../monid-review
git switch -c feat/aipersona fb1d468956c7d117c28e389d6ee7595677024569
git apply --check "$patch"
git apply --index "$patch"
deno task check
deno task ids:check
bash scripts/test-ci.sh connectors/aipersona
```

The fixtures were recorded using `deno task record` against a local v2
server. Replay uses the compiled connector and no vendor key. The two live
tests are opt-in. Before release, rebase onto Monid's current main branch
and regenerate the ID lock with `deno task ids:check --update` if needed.

## Preserve existing v1 calls

For a deployment candidate with both versions, run from the AIpersona root.
Use a fresh destination and a clone of the public service repository.

```sh
git clone https://github.com/LOLA0786/aipersona-api.git ../aipersona-api
python3 integrations/monid/stage_service.py ../aipersona-api ../service-v2
.venv/bin/python -m uvicorn app:app --app-dir ../service-v2 --port 8001
```

The [staging helper](stage_service.py) copies the reviewed v1 source at
[e2c5b21](https://github.com/LOLA0786/aipersona-api/commit/e2c5b21ab058850f1e99cd00ccf92b6b5468b38f)
and adds the v2 router and numeric panel data. It never edits the source
checkout or deploys a service. Check for newer v1 changes before deploying.
The generated folder includes a Dockerfile for the combined API. Its
`/health` route preserves the v1 response. Check `/v2/markets` for the panel
engine and sizes.

## Verify a hosted release

After the combined service is deployed, run the first command from the AIpersona
root and the remaining checks in the patched Monid checkout.

```sh
python3 integrations/monid/verify.py https://aipersona-api.onrender.com
cd ../monid-review
AIPERSONA_LIVE=1 deno task test:live connectors/aipersona
deno fmt --check
deno lint
deno task check
deno task ids:check
bash scripts/test-ci.sh
```

Review the [hosted docs](https://aipersona-api.onrender.com/docs). Refresh
the recordings against the deployed service and compare the returned counts.
Follow the [upstream submission guide](https://github.com/monid-ai/monid#writing-a-connector)
after the release checks pass. Monid requests the pull request link, company
name and API documentation for review.
