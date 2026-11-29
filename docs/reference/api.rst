Service API
===========

Opening ``/`` redirects to ``/docs``. The first public endpoint is ``GET /health``, returning HTTP 200 and
``{"status": "ok"}``. Explore ``/docs`` and ``/openapi.json`` on the running
service. Liveness does not assert external dependency readiness.

.. automodule:: app.contracts.health
   :members:

.. automodule:: app.main
   :members: create_app


``GET /ready`` returns ``{"status": "ready"}`` for the configured core service.
It does not contact optional model providers.

The configured research application also exposes research execution, persisted
run inspection, explicit resume/cancel, UUID artifact downloads and offline
capability metadata. See the :doc:`../generated/api` for its complete generated
OpenAPI schema and :doc:`../application/quickstart` for a copyable fixture task.
Readiness returns 503 if configured operational state or its schema is unavailable;
liveness remains independent.
