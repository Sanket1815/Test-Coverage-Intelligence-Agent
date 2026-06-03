#!/usr/bin/env bash
# Deploy backend to Google Cloud Run.
set -euo pipefail

PROJECT="${GOOGLE_CLOUD_PROJECT:?Set GOOGLE_CLOUD_PROJECT}"
REGION="${VERTEX_AI_LOCATION:-us-central1}"
IMAGE="gcr.io/${PROJECT}/testguard:$(git rev-parse --short HEAD)"

echo "Building image: ${IMAGE}"
docker build -t "${IMAGE}" .
docker push "${IMAGE}"

echo "Deploying to Cloud Run…"
gcloud run deploy testguard \
  --image "${IMAGE}" \
  --region "${REGION}" \
  --platform managed \
  --memory 2Gi \
  --cpu 2 \
  --min-instances 0 \
  --max-instances 10 \
  --timeout 300 \
  --set-env-vars "GOOGLE_CLOUD_PROJECT=${PROJECT}" \
  --allow-unauthenticated

echo "Deploy complete."
