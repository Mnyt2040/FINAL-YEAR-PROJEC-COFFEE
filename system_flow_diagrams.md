# Coffee Quality Prediction System - Flow Diagrams
# Copy any of these Mermaid code blocks to https://mermaid.live/ to view the diagrams

## 1. Overall System Flow Diagram
```mermaid
graph TD
    A[User] --> B{Authentication Required?}
    B -->|Yes| C[Login/Register Page]
    B -->|No| D[Dashboard]

    C --> E[Email/Password Login]
    E --> F{2FA Enabled?}
    F -->|Yes| G[OTP Verification<br/>Email/Screen]
    F -->|No| H[Direct Login]
    G --> I[Verify OTP]
    I -->|Success| J[Authenticated]
    I -->|Fail| K[Retry/Login Failed]
    H --> J
    J --> D

    D[Dashboard] --> L[Overview Metrics<br/>Recent Predictions<br/>Quick Stats]

    M[Sidebar Navigation] --> N[Predict Single]
    M --> O[Batch Upload]
    M --> P[History]
    M --> Q[Analytics]
    M --> R[Model Info]
    M --> S[Profile]
    M --> T{Admin Role?}
    T -->|Yes| U[Admin Panel]

    N --> V[Input Coffee Features<br/>Aroma, Flavor, etc.]
    V --> W[Feature Engineering<br/>Overall Score, Ratios]
    W --> X[XGBoost Model<br/>Predict Quality Class]
    X --> Y[Output: Class, Confidence,<br/>Score, Recommendations]
    Y --> Z[Save to Database]
    Z --> AA[Display Results]

    O --> BB[Upload CSV/PKL File]
    BB --> CC[Validate Columns<br/>Required: Aroma, Flavor, etc.]
    CC -->|Valid| DD[Batch Processing Loop]
    CC -->|Invalid| EE[Error: Missing Columns]
    DD --> FF[Process Each Sample<br/>Feature Engineering + Prediction]
    FF --> GG[Generate Recommendations<br/>Based on Quality & Confidence]
    GG --> HH[Save All Results]
    HH --> II[Display Summary<br/>Charts, Detailed Analysis]
    II --> JJ[Export Options<br/>CSV, JSON, Markdown]

    P --> KK[Load Predictions<br/>User/Admin Scope]
    KK --> LL[Search & Filter<br/>Date, Country, Quality, etc.]
    LL --> MM[Display Results Table]
    MM --> NN[Export Formats<br/>CSV, Markdown, JSON]

    Q --> OO[Load Analytics Data]
    OO --> PP[Country Analysis<br/>Altitude vs Quality<br/>Time Trends<br/>Feature Correlations]
    PP --> QQ[Generate Insights<br/>Recommendations]

    R --> RR[Model Performance<br/>Feature Importance<br/>Comparison Charts<br/>Technical Reports]

    S --> SS[Profile Management<br/>Update Info<br/>View Statistics]

    U --> TT[User Management<br/>Create/Edit/Delete Users<br/>System Reports]

    style A fill:#e1f5fe
    style D fill:#f3e5f5
    style N fill:#e8f5e8
    style O fill:#fff3e0
    style P fill:#fce4ec
    style Q fill:#f1f8e9
    style R fill:#e0f2f1
    style S fill:#f9fbe7
    style U fill:#ffebee
```

## 2. ML Prediction Data Flow
```mermaid
graph LR
    subgraph "User Input"
        UI1[Coffee Sensory Scores<br/>Aroma, Flavor, Aftertaste<br/>Acidity, Body, Balance]
        UI2[Processing Info<br/>Method, Variety, Country<br/>Altitude, Region]
    end

    subgraph "Feature Engineering"
        FE1[Calculate Overall Score<br/>Mean of 6 sensory attributes]
        FE2[Create Derived Features<br/>Balance/Acidity Ratio<br/>Flavor Complexity]
        FE3[Scale Features<br/>StandardScaler normalization]
    end

    subgraph "ML Model Pipeline"
        M1[XGBoost Classifier<br/>Trained on coffee quality data]
        M2[Multi-class Prediction<br/>Excellent, Good, Average, Poor]
        M3[Confidence Calculation<br/>Max probability from 4 classes]
    end

    subgraph "Output Processing"
        OP1[Quality Category Mapping<br/>Score → High/Good/Medium/Low]
        OP2[Business Recommendations<br/>Pricing, Market targeting<br/>Processing suggestions]
        OP3[Confidence Assessment<br/>High/Medium/Low confidence levels]
    end

    subgraph "Database Storage"
        DB1[Save Prediction Record<br/>User ID, timestamp, features<br/>Results, confidence]
        DB2[Update User Statistics<br/>Prediction count, averages]
    end

    UI1 --> FE1
    UI2 --> FE1
    FE1 --> FE2
    FE2 --> FE3
    FE3 --> M1
    M1 --> M2
    M2 --> M3
    M3 --> OP1
    OP1 --> OP2
    M3 --> OP3
    OP1 --> DB1
    OP2 --> DB1
    OP3 --> DB1
    DB1 --> DB2

    style UI1 fill:#e3f2fd
    style FE1 fill:#f3e5f5
    style M1 fill:#e8f5e8
    style OP1 fill:#fff3e0
    style DB1 fill:#fce4ec
```

## 3. System Architecture Components
```mermaid
graph TB
    subgraph "Frontend (Streamlit UI)"
        S1[Login/Register with 2FA]
        S2[Dashboard & Navigation]
        S3[Single Prediction Form]
        S4[Batch Upload Interface]
        S5[History with Search/Filter]
        S6[Analytics Dashboard]
        S7[Model Information]
        S8[User Profile]
        S9[Admin Panel]
    end

    subgraph "Backend Logic (Python)"
        B1[Authentication Module<br/>bcrypt hashing, OTP generation]
        B2[Coffee Model Wrapper<br/>XGBoost, feature engineering]
        B3[Database Manager<br/>SQLite, user/prediction storage]
        B4[Config Manager<br/>Environment variables, constants]
        B5[Email Service<br/>SMTP, OTP delivery]
    end

    subgraph "Data Layer"
        D1[(SQLite Database)]
        D2[User Table<br/>id, email, password_hash, role]
        D3[Predictions Table<br/>user_id, features, results, timestamp]
        D4[Models Table<br/>version, performance metrics]
    end

    subgraph "ML Components"
        M1[XGBoost Model<br/>.ubj file]
        M2[Model Components<br/>scaler, encoder, feature_columns]
        M3[Performance Metrics<br/>accuracy, precision, recall]
        M4[Feature Engineering<br/>Overall score, ratios]
    end

    subgraph "External Services"
        E1[Gmail SMTP<br/>OTP email delivery]
        E2[File System<br/>CSV/PKL uploads, exports]
    end

    S1 --> B1
    S2 --> B2
    S3 --> B2
    S4 --> B2
    S5 --> B3
    S6 --> B3
    S7 --> B2
    S8 --> B1
    S9 --> B1

    B1 --> D1
    B2 --> M1
    B3 --> D1
    B4 --> B1
    B4 --> B2
    B5 --> E1

    D1 --> D2
    D1 --> D3
    D1 --> D4

    M1 --> M2
    M1 --> M3
    B2 --> M4

    B5 --> E2

    style S1 fill:#e1f5fe
    style B1 fill:#f3e5f5
    style D1 fill:#e8f5e8
    style M1 fill:#fff3e0
    style E1 fill:#fce4ec
```

## How to View These Diagrams:

1. **Online Mermaid Editor**: Go to https://mermaid.live/
2. **Copy & Paste**: Copy any of the code blocks above (between the ```mermaid and ```)
3. **Click "Render"**: The diagram will appear instantly
4. **Save/Export**: You can download as PNG/SVG

## Alternative Methods:

1. **VS Code**: Install "Mermaid Preview" extension
2. **GitHub**: Create a .md file and paste the code
3. **Draw.io**: Import Mermaid diagrams
4. **Any text editor**: Save as .mmd file and use online viewers

The diagrams show:
- Complete user flow from login to all features
- How ML predictions work internally
- System architecture and component interactions