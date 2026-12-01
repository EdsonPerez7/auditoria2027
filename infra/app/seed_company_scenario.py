"""Poblador idempotente del escenario empresarial (FinTech Andina S.A.C. - Grupo 3 UNMSM).

Consume exclusivamente la API REST oficial del backend usando credenciales desde entorno
(cumpliendo estrictamente la regla de Cero Hardcoding).
"""

import json
import os
import urllib.error
import urllib.request

BASE = os.environ.get("AUDIT_API_BASE_URL", "http://127.0.0.1:8090/api/v1").rstrip("/")
ADMIN_EMAIL = os.environ["DEFAULT_ADMIN_EMAIL"]
ADMIN_PASSWORD = os.environ["DEFAULT_ADMIN_PASSWORD"]
TEAM_DEMO_PASSWORD = os.environ.get("TEAM_DEMO_PASSWORD", ADMIN_PASSWORD)


def req(method: str, path: str, body=None, token: str | None = None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(r, timeout=30) as resp:
            return resp.status, json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        raw = e.read().decode()
        return e.code, json.loads(raw) if raw.startswith("{") else {"raw": raw}


def main():
    st, login = req("POST", "/auth/login", {"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD})
    assert st == 200, f"Login failed: {login}"
    token = login["data"]["access_token"]
    print("Autenticado como:", login["data"]["user"]["email"])

    # 1. Cuentas RBAC para los 4 integrantes del Grupo 3
    team_users = [
        ("edson.perez@auditoria-iso27001.com", "Perez Rojas Frey Edson", "ADMIN"),
        ("gustavo.vila@auditoria-iso27001.com", "Vila Valenzuela Gustavo Alejandro", "AUDITOR"),
        ("mario.sanchez@auditoria-iso27001.com", "Sánchez Mirones Mario Eduardo", "RISK_OWNER"),
        ("jose.valencia@auditoria-iso27001.com", "Valencia Garriazo Jose Carlos", "VIEWER"),
    ]
    created_users = 0
    for email, name, role in team_users:
        st, _ = req(
            "POST",
            "/auth/users",
            {"email": email, "full_name": name, "password": TEAM_DEMO_PASSWORD, "role_code": role},
            token=token,
        )
        if st == 201:
            created_users += 1
    print(f"Usuarios RBAC Grupo 3 creados: {created_users} (existentes preservados)")

    # 2. Inventario de 6 Activos Criticos de la Empresa Auditada
    assets_spec = [
        {
            "code": "SRV-PROD-01",
            "name": "Servidor de Aplicaciones Producción (srv-empresa-prod-01)",
            "description": "Servidor Ubuntu 24.04 ARM64 monitoreado en tiempo real por Agente Wazuh ID 001.",
            "asset_type_code": "SERVER",
            "criticality_code": "CRITICAL",
            "hostname_or_ip": "srv-empresa-prod-01",
            "environment": "PRODUCTION",
            "iso_control_codes": ["A.8.5", "A.8.8", "A.8.9", "A.8.15", "A.8.32"],
        },
        {
            "code": "DB-CLIENTES-01",
            "name": "Base de Datos Core Clientes y Transacciones (PostgreSQL)",
            "description": "Motor relacional normalizado en 3FN con información financiera y PII de clientes.",
            "asset_type_code": "DATABASE",
            "criticality_code": "CRITICAL",
            "hostname_or_ip": "db-core.empresa.internal",
            "environment": "PRODUCTION",
            "iso_control_codes": ["A.5.34", "A.8.3", "A.8.11", "A.8.13", "A.8.24"],
        },
        {
            "code": "APP-PORTAL-WEB",
            "name": "Portal Web y API Transaccional de Clientes",
            "description": "Aplicación web expuesta a clientes vía Cloudflare Edge y API REST.",
            "asset_type_code": "WEB_APP",
            "criticality_code": "HIGH",
            "hostname_or_ip": "api.fintech-andina.pe",
            "environment": "PRODUCTION",
            "iso_control_codes": ["A.8.20", "A.8.25", "A.8.26", "A.8.28"],
        },
        {
            "code": "NET-PERIMETER-CF",
            "name": "Perímetro Zero Trust y Túnel Cifrado Cloudflare",
            "description": "Capa de protección perimetral, TLS 1.3 y túnel saliente sin puertos expuestos.",
            "asset_type_code": "NETWORK",
            "criticality_code": "HIGH",
            "hostname_or_ip": "edge.cloudflare.net",
            "environment": "PRODUCTION",
            "iso_control_codes": ["A.8.20", "A.8.21", "A.8.22", "A.8.24"],
        },
        {
            "code": "END-ADMIN-OPS",
            "name": "Estaciones de Trabajo de Administradores TI y Auditores",
            "description": "Equipos corporativos con acceso privilegiado a infraestructura cloud y SGSI.",
            "asset_type_code": "ENDPOINT",
            "criticality_code": "MEDIUM",
            "hostname_or_ip": "corp-lan-admin",
            "environment": "CORPORATE",
            "iso_control_codes": ["A.6.7", "A.8.1", "A.8.2", "A.8.7"],
        },
        {
            "code": "INF-BACKUP-SGSI",
            "name": "Respaldos Cifrados y Documentación Normativa SGSI",
            "description": "Backups diarios automatizados, políticas aprobadas y evidencias de auditoría.",
            "asset_type_code": "INFORMATION",
            "criticality_code": "HIGH",
            "hostname_or_ip": "vault.backup.internal",
            "environment": "PRODUCTION",
            "iso_control_codes": ["A.5.1", "A.5.12", "A.5.33", "A.8.13"],
        },
    ]

    for a in assets_spec:
        req("POST", "/assets", a, token=token)

    _, assets_resp = req("GET", "/assets", token=token)
    assets_by_code = {a["code"]: a["id"] for a in assets_resp["data"]}
    print(f"Activos registrados totales: {len(assets_by_code)}")

    # 3. Evaluacion realista de controles ISO/IEC 27001:2022 en los 4 dominios (A.5, A.6, A.7, A.8)
    assessments = [
        # A.5 Organizacionales
        ("A.5.1", "COMPLIANT", "Política General de Seguridad de la Información aprobada por Gerencia General v2.1."),
        ("A.5.2", "COMPLIANT", "Matriz RACI del SGSI formalizada (CISO, Auditor Líder, Responsable de Riesgos)."),
        ("A.5.3", "COMPLIANT", "Roles RBAC segregados en plataforma (ADMIN, AUDITOR, RISK_OWNER, VIEWER)."),
        ("A.5.4", "COMPLIANT", "Actas de comité trimestral de seguridad firmadas por Alta Dirección."),
        ("A.5.5", "PARTIAL", "Directorio de contactos CSIRT/Autoridad de Datos Personales pendiente de actualización anual."),
        ("A.5.7", "COMPLIANT", "Suscripción activa a boletines CVE y reglas de inteligencia de amenazas en Wazuh."),
        ("A.5.8", "PARTIAL", "Checklist de seguridad integrado en proyectos nuevos; pendiente en proyectos heredados."),
        ("A.5.9", "COMPLIANT", "Inventario centralizado de activos críticos con propietarios y criticidad en PostgreSQL 3FN."),
        ("A.5.10", "COMPLIANT", "Política de uso aceptable firmada por el 100% del personal."),
        ("A.5.12", "COMPLIANT", "Esquema de clasificación en 4 niveles (Público, Interno, Confidencial, Restringido)."),
        ("A.5.15", "PARTIAL", "Control de acceso RBAC vigente; Wazuh detectó intentos de fuerza bruta SSH sin bloqueo automático."),
        ("A.5.16", "NON_COMPLIANT", "Hallazgo Wazuh: creación de cuenta local no autorizada (svc_backdoor_demo) fuera de flujo IAM."),
        ("A.5.17", "PARTIAL", "Política de contraseñas robusta en apps; pendiente rotación automática de llaves SSH."),
        ("A.5.18", "PARTIAL", "Revisión semestral de privilegios ejecutada; falta revocación automatizada."),
        ("A.5.23", "COMPLIANT", "Servicios en Oracle Cloud y Cloudflare con aislamiento de red y túnel cifrado sin puertos públicos."),
        ("A.5.24", "COMPLIANT", "Plan de respuesta a incidentes documentado con flujo SIEM Wazuh → Dictamen IA."),
        ("A.5.25", "COMPLIANT", "Triaje continuo de alertas Wazuh con clasificación de severidad y escalamiento."),
        ("A.5.26", "PARTIAL", "Playbooks definidos; pendiente ejercicio de simulacro anual completo."),
        ("A.5.28", "COMPLIANT", "Preservación de logs JSON originales y bitácora de auditoría en PostgreSQL."),
        ("A.5.30", "PARTIAL", "Plan de continuidad TIC redactado; pruebas de restauración programadas para Q1."),
        ("A.5.33", "COMPLIANT", "Registros de auditoría protegidos con acceso restringido y respaldos."),
        ("A.5.34", "PARTIAL", "Cumplimiento Ley de Protección de Datos Personales en curso; pendiente anonimización en QA."),
        ("A.5.36", "PARTIAL", "Revisión técnica continua vía Wazuh SCA muestra cumplimiento CIS de 52% (< 80% objetivo)."),
        ("A.5.37", "COMPLIANT", "Procedimientos operativos y despliegue Docker documentados en repositorio Git."),
        # A.6 Personas
        ("A.6.1", "COMPLIANT", "Verificación de antecedentes aplicada a todo ingreso a áreas de TI y Operaciones."),
        ("A.6.2", "COMPLIANT", "Cláusulas de seguridad de la información incluidas en contratos laborales."),
        ("A.6.3", "COMPLIANT", "Programa anual de concienciación en phishing y seguridad completado al 94%."),
        ("A.6.4", "COMPLIANT", "Reglamento interno incluye proceso disciplinario ante incidentes de seguridad."),
        ("A.6.5", "PARTIAL", "Checklist de offboarding definido; pendiente automatizar baja inmediata en servidores Linux."),
        ("A.6.6", "COMPLIANT", "Acuerdos de confidencialidad (NDA) firmados por empleados y proveedores."),
        ("A.6.7", "PARTIAL", "Acceso remoto vía HTTPS/TLS; pendiente obligatoriedad de VPN corporativa para todos los equipos."),
        ("A.6.8", "COMPLIANT", "Canal oficial de reporte de incidentes y monitoreo SIEM operativo."),
        # A.7 Fisicos
        ("A.7.1", "COMPLIANT", "Centro de datos en Oracle Cloud (certificación ISO 27001/SOC2) y oficina con control biométrico."),
        ("A.7.2", "COMPLIANT", "Registro de visitantes y tarjetas de proximidad en sede administrativa."),
        ("A.7.3", "COMPLIANT", "Acceso restringido a cuartos de comunicaciones."),
        ("A.7.4", "COMPLIANT", "Cámaras CCTV 24/7 con retención de 30 días en accesos."),
        ("A.7.5", "COMPLIANT", "Protección contra incendios y sensores ambientales en infraestructura cloud."),
        ("A.7.7", "PARTIAL", "Política de escritorio limpio difundida; 2 observaciones menores en inspección interna."),
        ("A.7.10", "NOT_APPLICABLE", "No se utilizan medios removibles físicos (USB/cintas) por política de nube."),
        ("A.7.11", "COMPLIANT", "UPS y redundancia eléctrica garantizada por proveedor cloud."),
        ("A.7.14", "COMPLIANT", "Procedimiento formal de borrado seguro y destrucción de discos obsoletos."),
        # A.8 Tecnologicos
        ("A.8.1", "PARTIAL", "Cifrado de disco habilitado en laptops; falta agente EDR en 15% de endpoints."),
        ("A.8.2", "NON_COMPLIANT", "Hallazgo Wazuh: múltiples intentos fallidos de sudo y privilegios administrativos sin MFA."),
        ("A.8.3", "COMPLIANT", "Restricción de acceso a BD únicamente por red privada interna Docker."),
        ("A.8.4", "COMPLIANT", "Código fuente en GitHub con control de versiones, .gitignore estricto y cero secretos."),
        ("A.8.5", "NON_COMPLIANT", "Hallazgo Wazuh: ataque de fuerza bruta SSH detectado; falta MFA y bloqueo automático."),
        ("A.8.6", "COMPLIANT", "Monitoreo de RAM/CPU y límites estrictos de memoria por contenedor Docker."),
        ("A.8.7", "PARTIAL", "Rootcheck activo en Wazuh; pendiente integración de escaneo antimalware en tiempo real."),
        ("A.8.8", "PARTIAL", "Evaluación de vulnerabilidades y SCA activa; 46 checks CIS requieren remediación."),
        ("A.8.9", "NON_COMPLIANT", "Hallazgo Wazuh FIM/SCA: alteración no autorizada en /etc/empresa_app/database.conf y CIS al 52%."),
        ("A.8.13", "COMPLIANT", "Copias de seguridad automatizadas diarias de PostgreSQL verificadas."),
        ("A.8.15", "COMPLIANT", "Registro centralizado de eventos en Wazuh Indexer (OpenSearch) con correlación automática."),
        ("A.8.16", "COMPLIANT", "Monitoreo continuo 24/7 con agentes Wazuh activos y alertas en tiempo real."),
        ("A.8.17", "COMPLIANT", "Sincronización NTP activa en infraestructura Linux/Oracle Cloud."),
        ("A.8.20", "PARTIAL", "Perímetro Cloudflare activo; Wazuh registró intentos de SQLi y escaneo sobre la API."),
        ("A.8.21", "COMPLIANT", "Servicios expuestos exclusivamente vía Cloudflare Tunnel cifrado TLS 1.3."),
        ("A.8.22", "COMPLIANT", "Segregación de red mediante red privada aislada auditoria_net."),
        ("A.8.24", "COMPLIANT", "Cifrado TLS 1.3 en tránsito, contraseñas con bcrypt y tokens JWT firmados."),
        ("A.8.25", "COMPLIANT", "Arquitectura Clean + MVC, pruebas automatizadas pytest y auditoría estática Cero Hardcoding."),
        ("A.8.28", "PARTIAL", "Consultas parametrizadas ORM en backend; pendiente activar reglas WAF personalizadas contra SQLi."),
        ("A.8.31", "COMPLIANT", "Separación explícita de configuración por variables de entorno (.env)."),
        ("A.8.32", "NON_COMPLIANT", "Hallazgo Wazuh FIM: cambio en archivo crítico de producción sin ticket de cambio aprobado."),
    ]
    for code, status_code, notes in assessments:
        req(
            "PUT",
            f"/iso-controls/{code}/assessment",
            {"status_code": status_code, "notes": notes},
            token=token,
        )
    print(f"Controles ISO 27001:2022 evaluados: {len(assessments)}")

    # 4. Evidencias auditables en controles clave
    evidences = [
        ("A.5.1", "Política General de SGSI v2.1", "Documento firmado por Alta Dirección con alcance ISO/IEC 27001:2022.", "POLICY"),
        ("A.5.9", "Exportación de Inventario de Activos 3FN", "6 activos críticos clasificados con propietario y controles asociados.", "REPORT"),
        ("A.8.4", "Auditoría Estática Cero Hardcoding (pytest)", "6/6 pruebas automáticas aprobadas verificando ausencia de secretos en código.", "TEST_RESULT"),
        ("A.8.9", "Reporte CIS Benchmark Wazuh SCA", "Escaneo automático ejecutado por Wazuh 4.14.9 (183 checks).", "WAZUH_SCA"),
        ("A.8.15", "Verificación Cluster Wazuh Indexer (Green)", "Ingesta continua de telemetría SIEM y mapeo declarativo SSOT.", "LOG_SNAPSHOT"),
        ("A.8.24", "Certificados TLS Mutuos Wazuh & Cloudflare Edge", "Cifrado TLS en comunicación Manager-Indexer y HTTPS público.", "CERTIFICATE"),
    ]
    for code, title, desc, ev_type in evidences:
        _, detail = req("GET", f"/iso-controls/{code}", token=token)
        existing_titles = {e["title"] for e in detail["data"].get("evidences", [])}
        if title not in existing_titles:
            req(
                "POST",
                f"/iso-controls/{code}/evidences",
                {"title": title, "description": desc, "evidence_type": ev_type},
                token=token,
            )
    print("Evidencias auditables verificadas.")

    # 5. Registro de Riesgos distribuidos en toda la Matriz 5x5
    srv_id = assets_by_code.get("SRV-PROD-01") or next(iter(assets_by_code.values()))
    db_id = assets_by_code.get("DB-CLIENTES-01", srv_id)
    web_id = assets_by_code.get("APP-PORTAL-WEB", srv_id)
    net_id = assets_by_code.get("NET-PERIMETER-CF", srv_id)
    end_id = assets_by_code.get("END-ADMIN-OPS", srv_id)
    inf_id = assets_by_code.get("INF-BACKUP-SGSI", srv_id)

    risks_spec = [
        {
            "code": "RSK-002",
            "title": "Compromiso de servidor por ataque de fuerza bruta SSH",
            "threat_description": "Atacante externo ejecuta diccionario automatizado contra credenciales SSH.",
            "vulnerability_description": "Ausencia de MFA y bloqueo automático ante fallos reiterados (detectado por Wazuh).",
            "asset_id": srv_id,
            "inherent_likelihood": 5,
            "inherent_impact": 5,
            "residual_likelihood": 4,
            "residual_impact": 5,
            "treatment_code": "MITIGATE",
            "treatment_plan": "Deshabilitar login por contraseña SSH, exigir llaves ed25519 + Active Response Wazuh.",
            "iso_control_codes": ["A.5.15", "A.8.5", "A.8.15"],
        },
        {
            "code": "RSK-003",
            "title": "Creación de cuentas ocultas y escalamiento de privilegios (Backdoor)",
            "threat_description": "Actor interno o atacante crea usuario privilegiado sin autorización.",
            "vulnerability_description": "Falta flujo IAM centralizado y aprobación de cambios para cuentas locales.",
            "asset_id": srv_id,
            "inherent_likelihood": 4,
            "inherent_impact": 5,
            "residual_likelihood": 4,
            "residual_impact": 4,
            "treatment_code": "MITIGATE",
            "treatment_plan": "Alertamiento inmediato en Wazuh sobre useradd/sudo y revisión semanal de privilegios.",
            "iso_control_codes": ["A.5.16", "A.5.18", "A.8.2"],
        },
        {
            "code": "RSK-004",
            "title": "Alteración no autorizada de archivos de configuración críticos (FIM)",
            "threat_description": "Deshabilitación maliciosa o accidental de TLS en database.conf.",
            "vulnerability_description": "Cambios directos en producción sin control de cambios ni protección inmutable.",
            "asset_id": db_id,
            "inherent_likelihood": 4,
            "inherent_impact": 4,
            "residual_likelihood": 3,
            "residual_impact": 4,
            "treatment_code": "MITIGATE",
            "treatment_plan": "Monitoreo FIM en tiempo real con Wazuh y despliegue inmutable vía CI/CD.",
            "iso_control_codes": ["A.8.9", "A.8.32", "A.8.24"],
        },
        {
            "code": "RSK-005",
            "title": "Exfiltración de datos mediante inyección SQL en API pública",
            "threat_description": "Intento de extracción de tabla de usuarios vía parámetros manipulados (SQLi).",
            "vulnerability_description": "Reglas WAF personalizadas pendientes de endurecimiento frente a escáneres sqlmap.",
            "asset_id": web_id,
            "inherent_likelihood": 4,
            "inherent_impact": 5,
            "residual_likelihood": 2,
            "residual_impact": 5,
            "treatment_code": "MITIGATE",
            "treatment_plan": "Mantener ORM parametrizado, activar WAF gestionado en Cloudflare y monitoreo Wazuh.",
            "iso_control_codes": ["A.8.20", "A.8.25", "A.8.28"],
        },
        {
            "code": "RSK-006",
            "title": "Fuga de información por pérdida o malware en laptop administrativa",
            "threat_description": "Robo físico o infección por ransomware en estación de trabajo remota.",
            "vulnerability_description": "15% de endpoints aún pendientes de despliegue completo de agente EDR.",
            "asset_id": end_id,
            "inherent_likelihood": 3,
            "inherent_impact": 4,
            "residual_likelihood": 3,
            "residual_impact": 3,
            "treatment_code": "MITIGATE",
            "treatment_plan": "Completar despliegue EDR al 100% y reforzar cifrado completo de disco.",
            "iso_control_codes": ["A.6.7", "A.8.1", "A.8.7"],
        },
        {
            "code": "RSK-007",
            "title": "Indisponibilidad temporal del túnel de comunicaciones Edge",
            "threat_description": "Fallo en proceso de túnel o interrupción de proveedor de red.",
            "vulnerability_description": "Dependencia de una única instancia de túnel sin réplica activa.",
            "asset_id": net_id,
            "inherent_likelihood": 3,
            "inherent_impact": 3,
            "residual_likelihood": 2,
            "residual_impact": 3,
            "treatment_code": "TRANSFER",
            "treatment_plan": "Configurar réplica de Cloudflare Tunnel con SLA del proveedor cloud.",
            "iso_control_codes": ["A.5.30", "A.8.14", "A.8.21"],
        },
        {
            "code": "RSK-008",
            "title": "Corrupción silenciosa de respaldos históricos del SGSI",
            "threat_description": "Fallo de restauración al recuperar base de datos ante desastre.",
            "vulnerability_description": "Pruebas periódicas de restauración ejecutadas solo de forma semestral.",
            "asset_id": inf_id,
            "inherent_likelihood": 2,
            "inherent_impact": 4,
            "residual_likelihood": 1,
            "residual_impact": 3,
            "treatment_code": "ACCEPT",
            "treatment_plan": "Mantener respaldos diarios automatizados y calendarizar prueba trimestral.",
            "iso_control_codes": ["A.8.13", "A.5.33"],
        },
    ]
    created_risks = 0
    for rk in risks_spec:
        st, _ = req("POST", "/risks", rk, token=token)
        if st == 201:
            created_risks += 1
    print(f"Riesgos nuevos registrados: {created_risks}")

    # 6. Sincronizar Wazuh y mostrar resumen final del dashboard
    st, sync = req("POST", "/wazuh/sync", token=token)
    print("WAZUH SYNC:", sync.get("data"))
    st, dash = req("GET", "/dashboard", token=token)
    d = dash["data"]
    print("DASHBOARD FINAL:", {
        "compliance_%": d["compliance"]["overall_percentage"],
        "evaluated": f"{d['compliance']['evaluated_controls']}/{d['compliance']['total_controls']}",
        "agents": f"{d['wazuh']['active_agents']}/{d['wazuh']['total_agents']}",
        "total_alerts": d["wazuh"]["total_alerts"],
        "high_critical_alerts": d["wazuh"]["high_critical_alerts"],
        "total_risks": d["risks"]["total_risks"],
        "high_critical_risks": d["risks"]["high_critical_risks"],
    })


if __name__ == "__main__":
    main()
