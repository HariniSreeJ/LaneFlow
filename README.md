# LaneFlow AMR: Technical System Documentation
## Advanced Lane-Aware Multi-Robot Traffic Control

---

### 1. Introduction: The Intralogistics Challenge

As autonomous mobile robots (AMRs) increasingly take over material handling on dynamic factory floors, robust multi-robot orchestration becomes the core bottleneck. 

#### Current Problems in Industrial Robotics:
- **Deadlocks and Cyclic Waiting**: High traffic environments create gridlocks in narrow transit paths, requiring manual intervention.
- **Inefficient Pathing**: Basic routing fails to adjust for real-time congestion or temporary blockages, reducing overall factory throughput.
- **Safety Protocol Conflicts**: Blending fast-moving transit zones with human-interactive zones often leads to unpredictable robot behavior and sudden, unsafe stops.

---

### 2. Our Approach: The LaneFlow Solution

LaneFlow AMR transforms factory navigation from isolated path-planning into a **coordinated traffic management problem**.

| Feature | How it Solves the Problem |
| :--- | :--- |
| **Deterministic Reservation** | Each lane must be reserved before entry, preventing physical overlaps and collisions by design. |
| **Congestion-Aware A*** | Pathfinding is cost-weighted based on real-time heatmap data, pushing robots toward less crowded secondary lanes. |
| **Proactive Deadlock Detection** | A global "Wait-For Graph" is monitored for cyclic dependencies. If a cycle is detected, the system forces a yield/replan cycle. |
| **Dynamic Speed Scaling** | Robots utilize safety metadata to slow down in high-risk intersection zones, ensuring industrial compliance. |

---

### 3. System Architecture

The system follows a **Distributed Digital Twin** architecture, separating core intelligence (Python) from real-time visualization (React).

```mermaid
graph TD
    subgraph "Frontend (React Dashboard)"
        UI[Canvas Visualization]
        WS_Client[WebSocket Client]
        LOG[Live Event Feed]
        KPI[Metric Cards]
    end

    subgraph "Backend (Python Intelligence)"
        MAIN[main.py - FastAPI/WebSockets]
        ENV[environment.py - Global State]
        SIM[simulator.py - Execution Heartbeat]
        CNG[Congestion Manager]
        DDL[Deadlock Detector]
        
        subgraph "Robot Control Loop"
            RC[RobotController.py]
            TC[TrafficController.py]
            AS[AStarPlanner.py]
        end
    end

    WS_Client <-->|Real-time State Sync| MAIN
    MAIN --> ENV
    ENV --> SIM
    SIM --> RC
    RC --> TC
    TC --> AS
    SIM --> DDL
    SIM --> CNG
```

---

### 4. File-by-File Logic Workflow

The following is the step-by-step logic flow of the system:

1.  **Bootstrapping (`main.py`)**:
    - Initializes the `Environment`.
    - Spawns the `Simulator` as a background task.
    - Manages WebSocket clients for dashboard sync.

2.  **State Management (`environment.py`)**:
    - Builds the physical map (Graph Nodes and Lanes).
    - Initialises the robot fleet.
    - Aggregates all metrics (Throughput, Delay, Deadlocks) for the frontend.

3.  **The Heartbeat (`simulator.py`)**:
    - Runs at 20 ticks/second.
    - Calls the `RobotController` for every robot in every tick.

4.  **Tactical Execution (`RobotController.py`)**:
    - **Step 1: Check State**. Is the robot finished? Moving? Waiting?
    - **Step 2: Intent**. If at a node, request the next lane from `TrafficController`.
    - **Step 3: Act**. If move is approved, advance coordinates. If rejected, enter `WAITING` state.
    - **Step 4: Replan**. If waiting too long, trigger a reroute.

5.  **Safety Enforcement (`TrafficController.py`)**:
    - Consults the `LaneReservationManager` to see if a lane is locked.
    - Consults `SpeedControl` to determine the safe speed for the current zone.

6.  **Path Strategy (`AStarPlanner.py`)**:
    - Calculates the "Optimal Path" using a weighted cost function:
      `Cost = Distance + (HeatmapWeight * Congestion) + SafetyPenalty`.

7.  **System Health (`DeadlockDetector.py`)**:
    - Scans the fleet for cycles (Robot A waiting for B, who waits for A).
    - Resolves cycles by forcing the highest-wait robot to yield its locks and replan.

---

### 5. Performance Metrics Defined

- **Throughput**: Calculated live as `Total Completed Tasks / Elapsed Minutes`. This measures the factory's material handling capacity.
- **Average Delay**: Calculated as `Total Wait Ticks / Total Tasks`. This measures the efficiency of the routing and deadlock resolution logic.
- **Lane Heatmap**: A spatial analytics tool that tracks lane frequency to visualize bottlenecks.

---

> [!TIP]
> **Industrial Deployment**: This software stack is designed to be easily deployable on physical warehouse controllers. The `TrafficController` acts as a localized "Traffic Cop" that can run on edge-computing devices to manage high-traffic sectors.


### 6. Getting Started

### 1. Requirements
Ensure you have the following installed:
- Python 3.8+
- Node.js (v16+)
- npm

### 2. Launch Backend
```bash
cd lane-aware-amr-system/backend
pip install -r requirements.txt
python main.py
```
Backend runs at `http://localhost:8080` (API) and `ws://127.0.0.1:8080/ws` (Streaming).

### 3. Launch Frontend
```bash
cd lane-aware-amr-system/frontend
npm install
npm run dev
```
Open `http://localhost:5173` to view the dashboard.
