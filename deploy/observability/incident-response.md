# Incident Response Plan for Selar Sample API

## Overview
This document outlines the incident response procedures for the Selar Sample API deployment on EKS.

## Alert Classifications

### Critical Alerts
- **SelarAPIHighErrorRate**: Error rate > 10% for 5 minutes
- **SelarAPIPodCrashLooping**: Pod restarts detected

### Warning Alerts
- **SelarAPIHighLatency**: 95th percentile latency > 1s
- **SelarAPILowReplicas**: Available replicas < 2

## Response Procedures

### 1. High Error Rate
**Immediate Actions:**
1. Check application logs: `kubectl logs -n prod -l app=selar-sample-api --tail=100`
2. Verify service health: `kubectl get pods -n prod -l app=selar-sample-api`
3. Check ingress status: `kubectl get ingress -n prod`

**Investigation:**
- Review recent deployments
- Check resource usage metrics
- Examine external service dependencies

**Mitigation:**
- Scale replicas: `kubectl scale deployment selar-sample-api -n prod --replicas=4`
- Rollback if needed: `helm rollback selar-sample-api -n prod`

### 2. Pod Crash Looping
**Immediate Actions:**
1. Get pod status: `kubectl describe pod <pod-name> -n prod`
2. Check events: `kubectl get events -n prod --sort-by='.lastTimestamp'`
3. Review container logs: `kubectl logs <pod-name> -n prod --previous`

**Investigation:**
- Resource constraints (CPU/Memory)
- Configuration issues
- Health check failures

**Mitigation:**
- Increase resource limits
- Fix configuration
- Disable problematic health checks temporarily

### 3. High Latency
**Investigation:**
- Database connection issues
- Network latency
- Resource contention

**Mitigation:**
- Scale horizontally
- Optimize database queries
- Review network policies

### 4. Low Replicas
**Investigation:**
- Node capacity issues
- Resource constraints
- Scheduling problems

**Mitigation:**
- Check node resources: `kubectl describe nodes`
- Scale cluster if needed
- Adjust resource requests

## Monitoring Tools

### Prometheus Queries
- Error rate: `rate(http_requests_total{status=~"5.."}[5m]) / rate(http_requests_total[5m])`
- Latency: `histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))`
- Pod restarts: `increase(kube_pod_container_status_restarts_total[15m])`

### Grafana Dashboards
- Application metrics dashboard
- Infrastructure overview
- Error rate and latency trends

### CloudWatch Logs
- Application logs: `/aws/eks/selar/application`
- Container logs: `/aws/eks/selar/containers`

## Escalation Contacts
- DevOps Team: devops@selar.co
- Backend Team: backend@selar.co
- On-call Engineer: +1-xxx-xxx-xxxx

## Post-Incident Actions
1. Create incident report
2. Update runbooks
3. Implement preventive measures
4. Conduct blameless postmortem