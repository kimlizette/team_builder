# Pokemon Emerald Team Generator

A web application that helps you generate optimal Pokemon teams for battles against Gym Leaders, Elite Four members, and rivals in Pokemon Emerald.

## Architecture

⁠ mermaid
graph TB
    subgraph "Client Layer"
        A[React Frontend<br/>Vite Dev Server<br/>Port 3000]
        B[IBM Carbon Design System<br/>UI Components]
        C[SCSS Styling]
    end
    
    subgraph "API Layer"
        D[Express Server<br/>Port 5001]
        E[REST API Endpoints<br/>/api/encounters<br/>/api/encounter/:name<br/>/api/generate-team]
        F[CORS Middleware]
    end
    
    subgraph "Data Layer"
        G[encounters.json<br/>Opponent Data]
        H[Static Assets<br/>Pokemon Sprites<br/>Opponent Sprites]
    end
    
    subgraph "External Services"
        I[Python API<br/>Team Generation Algorithm]
    end
    
    A -->|HTTP Requests<br/>Axios| E
    A --> B
    A --> C
    E --> D
    D --> F
    D --> G
    D --> H
    E -->|Team Generation Request| I
    
    style A fill:#0f62fe,stroke:#333,stroke-width:2px,color:#fff
    style D fill:#198038,stroke:#333,stroke-width:2px,color:#fff
    style G fill:#f1c21b,stroke:#333,stroke-width:2px,color:#000
    style I fill:#0043ce,stroke:#333,stroke-width:2px,color:#fff
 ⁠

### Component Flow

1.⁠ ⁠*User Interface*: React components styled with IBM Carbon Design System
2.⁠ ⁠*API Proxy*: Vite dev server proxies ⁠ /api ⁠ requests to Express backend
3.⁠ ⁠*Backend Server*: Express handles API requests and serves static sprites
4.⁠ ⁠*Data Processing*: Server reads encounter data and coordinates with Python API
5.⁠ ⁠*Team Generation*: Python API processes opponent data and generates optimal team recommendations

## User Flow Diagram

⁠ mermaid
sequenceDiagram
    actor User
    participant UI as React Frontend
    participant Vite as Vite Dev Server
    participant Express as Express Server
    participant Data as encounters.json
    participant Python as Python API

    User->>UI: Select Starter Pokemon
    User->>UI: Select Opponent
    
    UI->>Vite: GET /api/encounters
    Vite->>Express: Proxy Request
    Express->>Data: Read Encounter List
    Data-->>Express: Return Encounters
    Express-->>Vite: JSON Response
    Vite-->>UI: Encounter List
    UI-->>User: Display Opponents
    
    User->>UI: Select Specific Encounter
    UI->>Vite: GET /api/encounter/:name
    Vite->>Express: Proxy Request
    Express->>Data: Read Encounter Details
    Data-->>Express: Opponent Pokemon Data
    Express-->>Vite: Encounter Details
    Vite-->>UI: Opponent Team Data
    UI-->>User: Display Opponent Team
    
    User->>UI: Click "Generate Team"
    UI->>Vite: POST /api/generate-team
    Vite->>Express: Proxy Request
    Express->>Python: Send Opponent Data + Starter
    Python->>Python: Run Team Generation Algorithm
    Python-->>Express: Recommended Team + Strategy
    Express-->>Vite: Team Recommendations
    Vite-->>UI: Display Generated Team
    UI-->>User: Show Team, Items, Tips
 ⁠

## Features

•⁠  ⁠*Starter Selection*: Choose from Torchic, Treecko, or Mudkip
•⁠  ⁠*Opponent Selection*: Select from all Gym Leaders, Elite Four members, and rival encounters
•⁠  ⁠*Dynamic Opponent Display*: View the opponent's Pokemon team with levels and types
•⁠  ⁠*Team Generation*: Generate a recommended 6-Pokemon team via Python algorithm
•⁠  ⁠*Comprehensive Recommendations*: Get item suggestions, berry recommendations, and battle tips
•⁠  ⁠*Modern UI*: Built with IBM Carbon Design System for a clean, professional look
•⁠  ⁠*Fast Development*: Powered by Vite for instant HMR and optimized builds

## Tech Stack

### Frontend

•⁠  ⁠React 18
•⁠  ⁠Vite (fast build tool with HMR)
•⁠  ⁠IBM Carbon Design System (@carbon/react)
•⁠  ⁠Axios for API calls
•⁠  ⁠SCSS for styling

### Backend

•⁠  ⁠Node.js
•⁠  ⁠Express
•⁠  ⁠CORS enabled
•⁠  ⁠REST API endpoints

## Installation

### Prerequisites

•⁠  ⁠Node.js (v14 or higher)
•⁠  ⁠npm or yarn

### Setup

1.⁠ ⁠Install dependencies:
``` 
⁠ bash
npm install
``` 

1.⁠ ⁠Compile the program

⁠ bash
npm run build
 ⁠

## Running the Application

### Development Mode

Run both frontend and backend concurrently:

``` 
⁠ bash
npm run dev
 ```

This will start:

•⁠  ⁠Backend server on ⁠ http://localhost:5001 ⁠
•⁠  ⁠Frontend development server on ⁠ http://localhost:3000 ⁠ (with Vite HMR)

## Encounters Available

•⁠  ⁠*8 Gym Leaders*: Roxanne, Brawly, Wattson, Flannery, Norman, Winona, Tate & Liza, Wallace
•⁠  ⁠*4 Elite Four*: Sidney, Phoebe, Glacia, Drake
•⁠  ⁠*1 Champion*: Wallace
•⁠  ⁠*5 Rival Battles*: May/Brendan encounters (Route 103, Route 110, Route 119, Lilycove City, Route 120 Final)

*Total: 18 encounters*
