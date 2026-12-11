.PHONY: one demo start stop logs status extension

# One-command evaluator setup: boot stack + open web UI
one demo start:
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

# Rebuild the Chrome extension pack (committed under apps/extension/dist)
extension:
	cd apps/extension && npm install && npm run build
	@echo
	@echo "Load unpacked in Chrome → $(CURDIR)/apps/extension/dist"
