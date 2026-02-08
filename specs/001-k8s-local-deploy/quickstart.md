# Quickstart Guide: Local Kubernetes Deployment (Minikube + Helm + AI DevOps)

**Feature Branch**: `001-k8s-local-deploy` | **Date**: 2026-02-08 | **Plan**: specs/001-k8s-local-deploy/plan.md

## Overview

This guide provides a high-level overview of how to deploy the Todo Chatbot to a local Kubernetes cluster using Minikube and Helm charts, leveraging AI-assisted DevOps tools. This quickstart assumes that all necessary tools are already installed and configured as per the project's setup instructions.

## Prerequisites

-   Docker Desktop (with Minikube enabled or as driver)
-   Minikube (running and configured)
-   Helm 3.x
-   kubectl
-   kubectl-ai (configured for your AI provider)
-   Kagent (configured for your AI provider)
-   Access to Docker AI Agent (Gordon) or a general-purpose AI for Dockerfile generation.

## Deployment Steps (High-Level)

The following steps outline the AI-driven deployment process. Actual commands will be generated and executed by AI agents in the implementation phase.

1.  **Containerize Applications (AI-Assisted)**:
    -   Prompt an AI (e.g., Docker AI Agent / Gordon or Claude Code) to generate Dockerfiles for both the `backend/` and `frontend/` applications.
    -   Prompt an AI to build and tag the Docker images locally.

2.  **Generate Helm Charts (AI-Assisted)**:
    -   Prompt an AI (e.g., kubectl-ai or Kagent) to generate Helm charts for both the frontend and backend applications. These charts will include `Deployment` and `Service` definitions, along with a configurable `values.yaml`.

3.  **Deploy to Minikube (AI-Assisted)**:
    -   Prompt `kubectl-ai` to deploy the generated Helm charts to the running Minikube cluster.

4.  **Verify Deployment**:
    -   Use `kubectl-ai` to check the status of deployed pods and services.
    -   Access the frontend UI via the Minikube service URL to ensure functionality.

5.  **Scale Backend (AI-Assisted)**:
    -   Prompt `kubectl-ai` to scale the backend deployment to a desired number of replicas.

6.  **Analyze Cluster Health (AI-Assisted)**:
    -   Prompt `Kagent` to analyze the Minikube cluster health and provide optimization suggestions.

## Post-Deployment Cleanup (Optional)

-   Prompt `kubectl-ai` to uninstall the Helm charts from the Minikube cluster.
-   Stop Minikube (`minikube stop`).
