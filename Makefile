.PHONY: demo start stop logs status

demo start:
	@chmod +x scripts/start-demo.sh
	./scripts/start-demo.sh

stop:
	docker compose down

logs:
	docker compose logs -f --tail=200

status:
	docker compose ps
	@curl -fsS http://localhost:8000/health && echo
	@curl -fsS http://localhost:5173/health && echo || true
