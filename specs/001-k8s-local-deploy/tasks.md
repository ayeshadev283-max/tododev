# Tasks: Local Kubernetes Deployment (Minikube + Helm + AI DevOps)

**Input**: Design documents from `/specs/001-k8s-local-deploy/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: No specific test tasks are explicitly requested in the feature specification beyond verification of deployment and functionality.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web app**: `backend/src/`, `frontend/src/`
- Paths shown below assume `new/specs/001-k8s-local-deploy/` for documentation and `backend/`, `frontend/` at the repository root for application code/Dockerfiles.

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic environment readiness.

- [x] T001 Verify Docker Desktop is installed and running, ensuring Kubernetes/Minikube is enabled if using Docker Desktop driver.
- [x] T002 Verify Minikube is installed and configured, and start a Minikube cluster (e.g., `minikube start --driver=docker`).
- [x] T003 Verify Helm 3.x is installed.
- [x] T004 Verify kubectl is installed and configured to connect to the Minikube cluster.
- [x] T005 Verify kubectl-ai is installed and configured.
- [x] T006 Verify Kagent is installed and configured.
- [x] T007 Prepare project directories for AI-generated artifacts: `backend/`, `frontend/` for Dockerfiles, and a temporary `helm-charts/` for Helm output at the repository root.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented (container image creation).

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T008 [P] Prompt AI to generate Dockerfile for the backend application, saving to `backend/Dockerfile`.
- [x] T009 [P] Prompt AI to generate Dockerfile for the frontend application, saving to `frontend/Dockerfile`.
- [x] T010 [P] Prompt AI to build and tag Docker image for backend application (e.g., `chattodo-backend:latest`), storing locally.
- [x] T011 [P] Prompt AI to build and tag Docker image for frontend application (e.g., `chattodo-frontend:latest`), storing locally.

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Deploy Chatbot to Local Kubernetes (Priority: P1) 🎯 MVP

**Goal**: Deploy frontend and backend to Minikube using Helm.

**Independent Test**: All pods running (backend and frontend), frontend UI accessible via Minikube service.

### Implementation for User Story 1

- [x] T012 [P] [US1] Prompt AI to generate Helm chart for the backend application, saving to `helm-charts/chattodo-backend/`.
- [x] T013 [P] [US1] Prompt AI to generate Helm chart for the frontend application, saving to `helm-charts/chattodo-frontend/`.
- [x] T014 [US1] Review generated Helm charts (`helm-charts/chattodo-backend/` and `helm-charts/chattodo-frontend/`) for correctness, configurable `values.yaml`, liveness/readiness probes, and resource requests/limits.
- [x] T015 [US1] Prompt `kubectl-ai` to deploy the backend Helm chart to Minikube.
- [ ] T016 [US1] Prompt `kubectl-ai` to deploy the frontend Helm chart to Minikube.
- [ ] T017 [US1] Use `kubectl-ai` to verify that all backend and frontend pods are running and healthy.
- [ ] T018 [US1] Retrieve the Minikube service URL for the frontend.
- [ ] T019 [US1] Verify that the frontend UI is accessible and functional via the retrieved URL.

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Scale Backend Replicas (Priority: P2)

**Goal**: Scale backend replicas using `kubectl-ai`.

**Independent Test**: `kubectl-ai` command executes, and the number of backend pods changes to the desired count.

### Implementation for User Story 2

- [ ] T020 [US2] Prompt `kubectl-ai` to scale the backend deployment to 3 replicas.
- [ ] T021 [US2] Use `kubectl-ai` to verify that the backend deployment now has 3 replicas running.
- [ ] T022 [US2] Prompt `kubectl-ai` to scale the backend deployment back to 1 replica.
- [ ] T023 [US2] Use `kubectl-ai` to verify that the backend deployment now has 1 replica running.

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Analyze Cluster Health (Priority: P2)

**Goal**: Analyze Minikube cluster health using `Kagent`.

**Independent Test**: `Kagent` provides a report on the cluster's health status and potential optimization suggestions.

### Implementation for User Story 3

- [ ] T024 [US3] Prompt `Kagent` to analyze the Minikube cluster health and provide a report.
- [ ] T025 [US3] Review the `Kagent` report for insights and optimization suggestions.

**Checkpoint**: All user stories should now be independently functional

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [ ] T026 Document prompts used for AI-generated artifacts for future reference in `new/specs/001-k8s-local-deploy/prompts_log.md`.
- [ ] T027 Document any iterations taken and issues found/resolved during deployment in `new/specs/001-k8s-local-deploy/deployment_notes.md`.
- [ ] T028 Perform cleanup: Prompt `kubectl-ai` to uninstall Helm charts from Minikube.

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3)
- **Polish (Final Phase)**: Depends on all desired user stories being complete

### User Story Dependencies

-   **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
-   **User Story 2 (P2)**: Can start after Foundational (Phase 2) - May integrate with US1 but should be independently testable
-   **User Story 3 (P3)**: Can start after Foundational (Phase 2) - May integrate with US1 but should be independently testable

### Within Each User Story

-   Core implementation before integration
-   Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks (T001-T007) are verification/setup and can be done in any order, with Minikube start being critical before subsequent steps.
- All Foundational tasks (T008-T011) marked [P] can run in parallel within Phase 2.
- Once Foundational phase completes, all user stories can start in parallel (if team capacity allows).
- Within User Story 1, tasks T012 and T013 (Helm chart generation) can run in parallel.

---

## Parallel Example: User Story 1

```bash
# Launch all Dockerfile generation and image builds for backend and frontend together:
Task: "T008 [P] Prompt AI to generate Dockerfile for the backend application, saving to `backend/Dockerfile`."
Task: "T009 [P] Prompt AI to generate Dockerfile for the frontend application, saving to `frontend/Dockerfile`."
Task: "T010 [P] Prompt AI to build and tag Docker image for backend application (e.g., `chattodo-backend:latest`), storing locally."
Task: "T011 [P] Prompt AI to build and tag Docker image for frontend application (e.g., `chattodo-frontend:latest`), storing locally."

# Launch Helm chart generation for backend and frontend together:
Task: "T012 [P] [US1] Prompt AI to generate Helm chart for the backend application, saving to `helm-charts/chattodo-backend/`."
Task: "T013 [P] [US1] Prompt AI to generate Helm chart for the frontend application, saving to `helm-charts/chattodo-frontend/`."
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1.  Complete Phase 1: Setup
2.  Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3.  Complete Phase 3: User Story 1
4.  **STOP and VALIDATE**: Test User Story 1 independently
5.  Deploy/demo if ready

### Incremental Delivery

1.  Complete Setup + Foundational → Foundation ready
2.  Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3.  Add User Story 2 → Test independently → Deploy/Demo
4.  Add User Story 3 → Test independently → Deploy/Demo
5.  Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1.  Team completes Setup + Foundational together
2.  Once Foundational is done:
    -   Developer A: User Story 1
    -   Developer B: User Story 2
    -   Developer C: User Story 3
3.  Stories complete and integrate independently

---

## Notes

-   [P] tasks = different files, no dependencies
-   [Story] label maps task to specific user story for traceability
-   Each user story should be independently completable and testable
-   Verify tests fail before implementing
-   Commit after each task or logical group
-   Stop at any checkpoint to validate story independently
-   Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence