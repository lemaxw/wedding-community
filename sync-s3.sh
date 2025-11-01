#!/usr/bin/env bash
# Sync only the local s3/ folder to the S3 bucket.
# Respects .s3ignore and invalidates only uploaded/changed CloudFront paths.

set -euo pipefail

: "${AWS_WEDDING_BUCKET:?Set AWS_WEDDING_BUCKET like s3://wedding}"
: "${AWS_WEDDING_DISTRIBUTION_CLOUDFRONT_ID:?Set AWS_WEDDING_DISTRIBUTION_CLOUDFRONT_ID to your CloudFront distribution ID}"
AWS_PROFILE="${AWS_PROFILE:-default}"
LOCAL_SRC_DIR="s3"   # Folder whose content is synced

echo "🚀 Syncing '$LOCAL_SRC_DIR/' → $AWS_WEDDING_BUCKET ..."

# --- Build excludes from .s3ignore
EXCLUDES=()
if [[ -f ".s3ignore" ]]; then
  while IFS= read -r line; do
    [[ -z "$line" || "$line" =~ ^# ]] && continue
    EXCLUDES+=(--exclude "$line")
  done < .s3ignore
fi

TMP=$(mktemp)
trap 'rm -f "$TMP"' EXIT

# --- DRY RUN to detect changes
aws s3 sync "$LOCAL_SRC_DIR" "$AWS_WEDDING_BUCKET" \
  "${EXCLUDES[@]}" \
  --delete \
  --exact-timestamps \
  --profile "$AWS_PROFILE" \
  --dryrun \
  --only-show-errors | tee "$TMP"

# --- Parse uploaded/copied (ignore deletes)
mapfile -t UPLOADED < <(
  sed -nE 's#^\(dryrun\) (upload|copy): .+ to s3://[^/]+/(.+)$#\2#p' "$TMP"
)

if [[ ${#UPLOADED[@]} -eq 0 ]]; then
  echo "✅ No new or changed files detected."
  aws s3 sync "$LOCAL_SRC_DIR" "$AWS_WEDDING_BUCKET" \
    "${EXCLUDES[@]}" \
    --delete \
    --exact-timestamps \
    --profile "$AWS_PROFILE" \
    --only-show-errors
  exit 0
fi

echo "🧾 Files to upload/copy:"
printf '  - %s\n' "${UPLOADED[@]}"

# --- REAL SYNC
aws s3 sync "$LOCAL_SRC_DIR" "$AWS_WEDDING_BUCKET" \
  "${EXCLUDES[@]}" \
  --delete \
  --exact-timestamps \
  --profile "$AWS_PROFILE" \
  --only-show-errors

# --- Invalidate CloudFront only for uploaded/copied paths
declare -A SEEN
PATHS=()
for p in "${UPLOADED[@]}"; do
  [[ -z "$p" ]] && continue
  # Remove trailing slash; CloudFront doesn’t like invalidation for directories
  p="/${p#./}"
  p="${p%/}"
  if [[ -z "${SEEN[$p]:-}" ]]; then
    SEEN[$p]=1
    PATHS+=("$p")
  fi
done

# --- Chunk invalidations (30 max per request)
chunk_and_invalidate() {
  local -n arr=$1
  local n=${#arr[@]}
  local i=0
  while (( i < n )); do
    local end=$(( i + 30 ))
    (( end > n )) && end=$n
    local slice=("${arr[@]:i:end-i}")
    echo "🚀 Creating CloudFront invalidation for ${#slice[@]} path(s)..."
    aws cloudfront create-invalidation \
      --distribution-id "$AWS_WEDDING_DISTRIBUTION_CLOUDFRONT_ID" \
      --paths "${slice[@]}" \
      --profile "$AWS_PROFILE" >/dev/null
    i=$end
  done
}

if [[ ${#PATHS[@]} -gt 0 ]]; then
  echo "🧹 Invalidation paths:"
  printf '  - %s\n' "${PATHS[@]}"
  chunk_and_invalidate PATHS
  echo "✅ Sync + invalidation completed."
else
  echo "ℹ️ No paths to invalidate."
fi
