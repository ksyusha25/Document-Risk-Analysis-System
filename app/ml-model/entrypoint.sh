#!/bin/bash
set -e

ollama serve &
OLLAMA_PID=$!

echo "Waiting for Ollama API..."
until curl -s http://127.0.0.1:11434/api/tags > /dev/null; do
  sleep 2
done

echo "Pulling model: ${OLLAMA_MODEL}"
ollama pull "${OLLAMA_MODEL}"

echo "Model is ready: ${OLLAMA_MODEL}"

wait ${OLLAMA_PID}