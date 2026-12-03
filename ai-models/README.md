# AgriSense AI Models

AgriSense uses:
- **Vision Model**: `linkanjarad/mobilenet_v2_1.0_224-plant-disease-identification` (PyTorch + Hugging Face `transformers`, 38 plant leaf disease classes trained on PlantVillage) paired with OpenCV CLAHE contrast enhancement, Laplacian blur scoring, and HSV foliage-ratio quality checks in `ai-service/app/disease_detector.py`.
- **Conversational AI**: OpenAI Chat Completions (`OPENAI_API_KEY`, configurable via `OPENAI_MODEL` and `OPENAI_BASE_URL`) with a bilingual Telugu & English agricultural knowledge fallback in `ai-service/app/services.py`.
