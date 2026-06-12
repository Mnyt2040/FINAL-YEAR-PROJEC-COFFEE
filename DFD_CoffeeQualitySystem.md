# Coffee Quality System Data Flow Diagrams

This file contains clear visual DFDs for the Coffee Quality Prediction System.
You can preview the Mermaid diagrams in:

- VS Code with a Mermaid preview extension
- GitHub Markdown preview
- https://mermaid.live

## DFD Legend

- External Entity: user or outside system
- Process: system activity that transforms data
- Data Store: saved system data
- Data Flow: movement of information between parts of the system

---

## 1. Context Diagram (Level 0)

```mermaid
flowchart LR
    classDef entity fill:#f3f7ff,stroke:#2f5aa8,stroke-width:2,color:#0f172a;
    classDef process fill:#fff3d6,stroke:#a16207,stroke-width:2,color:#111827;
    classDef store fill:#e8fff1,stroke:#15803d,stroke-width:2,color:#111827;

    U[Farmer / Quality Analyst / User]:::entity
    A[Administrator]:::entity
    E[Email Service / SMTP]:::entity
    X[External API Client]:::entity

    P((Coffee Quality Prediction System)):::process
    D[(System Database and Model Files)]:::store

    U -->|login data, coffee sample data,\nCSV uploads, profile updates| P
    P -->|predictions, confidence,\nanalytics, reports, history| U

    A -->|user management actions,\nsystem monitoring requests| P
    P -->|admin reports, user lists,\nsystem statistics| A

    P -->|OTP email request| E
    E -->|verification code delivery| P

    X -->|prediction request| P
    P -->|prediction response| X

    P <--> |users, predictions,\ndatasets, models| D
```

---

## 2. DFD Level 1

```mermaid
flowchart LR
    classDef entity fill:#f3f7ff,stroke:#2f5aa8,stroke-width:2,color:#0f172a;
    classDef process fill:#fff3d6,stroke:#a16207,stroke-width:2,color:#111827;
    classDef store fill:#e8fff1,stroke:#15803d,stroke-width:2,color:#111827;

    U[User]:::entity
    A[Admin]:::entity
    E[Email Service]:::entity
    X[API Client]:::entity

    P1((1.0 Authentication\nand Access Control)):::process
    P2((2.0 Single / Batch\nPrediction Processing)):::process
    P3((3.0 History,\nAnalytics and Reports)):::process
    P4((4.0 Admin and\nUser Management)):::process

    D1[(D1 Users)]:::store
    D2[(D2 Predictions)]:::store
    D3[(D3 Datasets)]:::store
    D4[(D4 Models / Components)]:::store

    U -->|registration, login,\nOTP entry| P1
    P1 -->|login status,\naccess granted| U
    P1 <--> |account data,\n2FA status, OTP| D1
    P1 -->|send OTP| E
    E -->|OTP delivery result| P1

    U -->|coffee attributes,\nCSV file upload| P2
    X -->|JSON prediction data| P2
    P2 <--> |trained model,\nfeature config| D4
    P2 <--> |uploaded dataset info| D3
    P2 -->|save prediction results| D2
    P2 -->|predicted class,\nconfidence, recommendations| U
    P2 -->|prediction response| X

    U -->|history request,\nanalytics request,\nreport export request| P3
    P3 <--> |saved predictions| D2
    P3 <--> |dataset metadata| D3
    P3 -->|charts, trends,\nexported reports| U

    A -->|create user, update role,\ndeactivate user, delete user| P4
    P4 <--> |user records| D1
    P4 <--> |prediction summaries| D2
    P4 -->|system stats,\nuser management results| A
```

---

## 3. Prediction Subsystem DFD

```mermaid
flowchart LR
    classDef entity fill:#f3f7ff,stroke:#2f5aa8,stroke-width:2,color:#0f172a;
    classDef process fill:#fff3d6,stroke:#a16207,stroke-width:2,color:#111827;
    classDef store fill:#e8fff1,stroke:#15803d,stroke-width:2,color:#111827;

    U[User / Analyst]:::entity

    P21((2.1 Capture Input Data)):::process
    P22((2.2 Validate and Clean Input)):::process
    P23((2.3 Engineer Features)):::process
    P24((2.4 Run XGBoost Prediction)):::process
    P25((2.5 Generate Result,\nConfidence and Advice)):::process
    P26((2.6 Save Prediction Record)):::process

    D2[(Predictions Table)]:::store
    D4[(Model File +\nScaler + Encoder)]:::store

    U -->|sensory scores,\ncountry, variety,\nprocessing, altitude| P21
    P21 -->|raw coffee sample data| P22
    P22 -->|cleaned input data| P23
    P23 -->|15-feature model vector| P24
    P24 <--> |model artifacts| D4
    P24 -->|predicted class,\nclass probabilities| P25
    P25 -->|result package| P26
    P26 -->|prediction record| D2
    P25 -->|quality class,\noverall score,\nconfidence,\nrecommendations| U
```

---

## 4. Main Data Stores Used by the System

```text
D1 Users
- username, email, password_hash, role, organization, country
- login status, failed attempts, lockout, 2FA fields

D2 Predictions
- input sensory values and origin data
- predicted_class, confidence, overall_score, model_version

D3 Datasets
- uploaded file metadata and row counts for batch processing

D4 Models / Components
- XGBoost model file
- scaler, label encoder, feature columns, performance metadata
```

## 5. Best Diagram for Presentation

If you need only one diagram for a report or defense, use:

- `DFD Level 1` for the full system view
- `Prediction Subsystem DFD` if the focus is specifically on how prediction data moves through the model
