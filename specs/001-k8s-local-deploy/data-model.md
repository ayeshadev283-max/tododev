# Data Model: Local Kubernetes Deployment (Minikube + Helm + AI DevOps)

**Feature Branch**: `001-k8s-local-deploy` | **Date**: 2026-02-08 | **Plan**: specs/001-k8s-local-deploy/plan.md

## Overview

This feature focuses on the deployment of an existing application and does not introduce new data models or modifications to existing application data structures. The key entities involved are Kubernetes-specific constructs that manage the application's lifecycle and resources.

## Key Entities (Kubernetes Concepts)

-   **Frontend Pod**: A single instance of the Todo Chatbot UI running within the Kubernetes cluster.
    -   **Attributes**: Container image, resource requests/limits, health probe configurations, port mappings.
    -   **Relationships**: Managed by a Frontend Deployment, exposed by a Frontend Service.
-   **Backend Pod**: One or more instances of the Todo Chatbot API & logic running within the Kubernetes cluster.
    -   **Attributes**: Container image, resource requests/limits, health probe configurations, replica count, port mappings.
    -   **Relationships**: Managed by a Backend Deployment, exposed by a Backend Service.
-   **Minikube Cluster**: The local Kubernetes environment where pods, deployments, and services are orchestrated.
    -   **Attributes**: Cluster configuration, available resources (CPU, Memory).
-   **Helm Chart**: A package containing all necessary Kubernetes resource definitions (Deployment, Service, etc.) for an application.
    -   **Attributes**: Chart metadata, configurable `values.yaml` parameters (image name/tag, replica count, resource limits, etc.).
    -   **Relationships**: Deploys Frontend and Backend Pods via their respective Deployments and Services.
-   **Container Image**: A lightweight, standalone, executable package of software that includes everything needed to run an application.
    -   **Attributes**: Image name, tag, base image, application code, dependencies.
    -   **Relationships**: Used by Frontend and Backend Deployments to create Pods.
