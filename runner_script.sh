#!/bin/bash
for i in $(seq 1 20); do
  code=$(curl -s -m 10 -o /tmp/resp -w "%{http_code}" -X PATCH -H "recaptcha-v3-response: test" "https://testnet-backend.bsquared.network/api/v2/tokens/0xf3514202e0297ebf4272376d19b3b47d8eaf3b2f/instances/$i/refetch-metadata")
  echo "PATCH $i -> $code $(head -c 120 /tmp/resp)"
  sleep 1
done
