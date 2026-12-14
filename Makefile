# Lệnh tắt cho dự án. Chạy `make help` để xem danh sách.
SHELL := /bin/bash
TF_DIR := infra/terraform/envs/dev
-include .env
export

.PHONY: help
help: ## Liệt kê các lệnh
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN{FS=":.*?## "}{printf "  \033[36m%-16s\033[0m %s\n",$$1,$$2}'

# ----------------------------------------------------------------- Local stack
up: ## Khởi động Postgres, Ollama, Cube, Grafana, Agent API, UI
	docker compose up -d --build
up-core: ## Chỉ Postgres, Cube, Grafana (dùng khi agent chưa viết xong)
	docker compose up -d postgres cube grafana
down: ## Dừng stack local
	docker compose down
models: ## Tải model LLM + embedding cho Ollama
	docker compose exec ollama ollama pull $(LLM_MODEL)
	docker compose exec ollama ollama pull $(EMBED_MODEL)

# ----------------------------------------------------------------- Terraform
tf-bootstrap: ## Tạo bucket lưu Terraform state (chạy 1 lần)
	cd infra/terraform/bootstrap && terraform init && terraform apply
tf-init: ## terraform init với backend S3
	cd $(TF_DIR) && terraform init -backend-config=backend.hcl
tf-plan: ## Xem thay đổi hạ tầng
	cd $(TF_DIR) && terraform plan
tf-apply: ## Dựng hạ tầng AWS
	cd $(TF_DIR) && terraform apply
tf-destroy: ## Xóa toàn bộ hạ tầng AWS (làm sau mỗi buổi lab để tiết kiệm)
	cd $(TF_DIR) && terraform destroy
iot-certs: ## Xuất chứng chỉ IoT ra secrets/
	cd $(TF_DIR) && terraform output -raw iot_certificate_pem > ../../../../secrets/sensor.pem.crt \
	  && terraform output -raw iot_private_key > ../../../../secrets/sensor.private.key
	curl -sSo secrets/AmazonRootCA1.pem https://www.amazontrust.com/repository/AmazonRootCA1.pem
	chmod 600 secrets/*.key

# ----------------------------------------------------------------- Pipeline
simulate: ## Chạy cảm biến giả lập qua IoT Core
	python ingestion/simulator/sensor_simulator.py --mode iot \
	  --endpoint $$(cd $(TF_DIR) && terraform output -raw iot_endpoint)
simulate-local: ## Cảm biến giả lập, in ra màn hình
	python ingestion/simulator/sensor_simulator.py --mode stdout --interval 2
poll-now: ## Gọi Lambda poller ngay (không chờ lịch)
	aws lambda invoke --function-name airq-dev-poller --payload '{}' --cli-binary-format raw-in-base64-out /dev/stdout
dbt-build: ## Chạy dbt seed + run + test trên Athena
	cd transform/dbt_air && dbt seed && dbt build
sync: ## Đồng bộ tầng gold từ Athena về Postgres
	python sync/athena_to_postgres.py --days 3
ingest-docs: ## Nạp tài liệu vào pgvector
	python rag/ingest_docs.py

# ----------------------------------------------------------------- Chất lượng
test: ## Unit test
	python -m pytest -q tests
eval: ## Chạy bộ câu hỏi đánh giá agent
	python eval/run_eval.py --out eval/results_$(subst :,_,$(LLM_MODEL)).csv
