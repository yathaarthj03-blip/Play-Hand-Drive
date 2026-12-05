# 🏎️ Play Hand Drive

> *Because buying a $300 force-feedback racing wheel is financially irresponsible when you already own two perfectly functional hands, a laptop webcam, and a willingness to look mildly unhinged in front of your coworkers.*

**Play Hand Drive** is a browser-based, split-screen, computer-vision endless racer where your upper limbs serve as a zero-latency (well, *near*-zero-latency) virtual steering wheel. Using real-time machine learning via **MediaPipe's `HandLandmarker`** running on WebAssembly, it tracks both of your hands, applies freshman-year trigonometry to calculate the angle between your palms, and translates that into frantic lane-weaving through a procedurally generated gauntlet of Indian highway traffic.

Left half of the screen: your live webcam feed, an augmented-reality steering wheel glued between your palms, and a judgmental HUD telling you when you're steering *"TOO MUCH"*.  
Right half of the screen: a 60 FPS HTML5 Canvas highway where a Formula 1 car shares asphalt with auto-rickshaws, cargo trucks, and potholes.

---

## 🧠 How It Is Built (The Architectural Manifesto)

In an era where a "Hello World" web app requires 47 microservices, a Kubernetes cluster, and 1.4 GB of `node_modules`, **Play Hand Drive** proudly embraces the radical philosophy of **the 1,018-line single-file monolith** (`index.html`), backed by a **30-line Python server** (`server.py`) that exists solely because modern browser security policies frown upon loading WebAssembly binaries over `file://`.

Here is what is actually happening under the hood while you pretend to drive an invisible Lamborghini at your desk:

### 1. Real-Time Computer Vision & Palm Trigonometry
* **Model:** Runs Google's `hand_landmarker.task` via `@mediapipe/tasks-vision` (WebAssembly, CPU delegate, `runningMode: "VIDEO"`, `numHands: 2`).
* **Centroid Estimation:** Rather than trusting a single jittery fingertip, the engine averages 5 structural palm landmarks—the wrist and the four metacarpophalangeal joints (`[0, 5, 9, 13, 17]`)—for each hand, then mirrors the X-axis (`1.0 - x`) so your brain doesn't short-circuit looking at a non-mirrored webcam.
* **Steering Vector:** Sorts the two palm centroids into `leftHand` and `rightHand`, checks that your grip width falls within a sane Euclidean distance (`0.05` to `0.95` normalized screen units), and computes the steering angle via:
  $$\theta = \operatorname{atan2}(\Delta y, \Delta x) \times \frac{180}{\pi}$$
* **Signal Filtering:** Raw webcam landmarks jitter like a double-espresso intern. The engine smooths the angle with an Exponential Moving Average (`SMOOTHING_ALPHA = 0.2`), clamps it to `[-90°, +90°]`, and applies an `8°` deadzone so minor hand tremors don't send you straight into a cargo truck.

### 2. Augmented Reality Steering Wheel Overlay
* Computes the midpoint between both palms and projects normalized MediaPipe coordinates into the `object-fit: cover` video container's actual rendered aspect ratio.
* Dynamically scales and rotates an inline SVG steering wheel (`smoothedWheelSize` with `0.05` lerp) directly onto your hands.
* Pairs it with a three-zone telemetry HUD (`PERFECT` in green, `MODERATE` in yellow, `TOO MUCH` in red—which doubles as unsolicited life advice).

### 3. The 60 FPS Canvas Game Engine
* **Frame-Rate Independent Physics:** Driven by `requestAnimationFrame` with clamped delta-time (`dt`) calculation, ramping highway velocity continuously from `BASE_SPEED` (`800 px/s`) up to a terrifying `MAX_SPEED` (`3000 px/s`).
* **Car-Specific Handling:** Lateral movement uses linear interpolation (`player.x += (targetX - player.x) * currentLerp`), where both speed multiplier and steering responsiveness scale with your chosen vehicle.
* **Forgiving AABB Hitboxes:** Uses Axis-Aligned Bounding Box collision detection with an intentional `hitboxShrink` margin (`Math.min(8, obs.width / 4)`) so near-misses feel heroic instead of infuriating.
* **Zero External Image Assets:** Every single player vehicle and traffic obstacle is a hand-crafted, gradient-shaded **inline SVG encoded as a Data URI** at runtime. No sprite sheets, no PNG downloads, no broken image links.
* **Procedural World Generation:** Renders scrolling grass verges, tiled sidewalks, yellow-and-slate curbs, dashed 3-lane highway dividers, and layered environmental props (ponds, drains, benches, potholes under vehicles; tree canopies rendered on the over-layer for depth).
* **Persistence:** Saves your personal distance record (`m`) to `localStorage` under `handDriveHighScore`.

### 4. The Minimalist Local Server (`server.py`)
* Built on Python's standard library (`http.server` + `socketserver.ThreadingMixIn`).
* Multi-threaded (`daemon_threads = True`) to prevent concurrent `.wasm` / `.mjs` / `.task` asset fetches from deadlocking single-threaded `SimpleHTTPRequestHandler`.
* Explicitly maps `.wasm` to `application/wasm` and `.mjs` to `application/javascript`, injects permissive CORS headers, and aggressively disables browser caching (`no-store, no-cache`).

---

## 🛠️ Tech Stack

| Layer | Technology | Why It's Here |
| :--- | :--- | :--- |
| **Core App & UI** | HTML5, CSS3 (Flexbox, CSS Variables, `backdrop-filter`) | Split-screen 50/50 layout engineered for both gameplay and shameless screen-recording. |
| **Game Engine** | Vanilla JavaScript (ES Modules) + HTML5 Canvas 2D | Zero frameworks, zero build steps, zero webpack existential crises. |
| **Computer Vision** | `@mediapipe/tasks-vision` (`^0.10.35`) + `hand_landmarker.task` | Real-time 21-point 3D hand landmark inference locally in the browser via WebAssembly. |
| **Visual Assets** | Procedural Inline SVGs (Data URIs) + Canvas Primitives | Crisp vector cars and traffic with gradients, windshields, and shadows—zero external asset requests. |
| **Local Server** | Python 3 (`http.server`, `socketserver.ThreadingMixIn`) | Serves WASM and ES modules over `http://localhost:8000` with proper MIME types and CORS. |
| **Launcher** | Windows Batch (`Play_Hand_Drive.bat`) | One double-click to boot the server and summon your browser. |
| **Storage** | Web `localStorage` | Remembers your best distance so you can compete against your past self. |

---

## 🚗 The Fleet & The Highway Menaces

### Playable Vehicles
Pick your weapon from the start-screen carousel:
1. **Starter Sedan** *(Level 1 • Easy Handling)* — `1.0x` speed, `1.0x` steering lerp. Sensible, red, responsible.
2. **Sleek Sedan** *(Level 2 • Better Handling)* — `1.2x` speed, `1.2x` steering lerp. Yellow and slightly overconfident.
3. **Premium SUV** *(Level 3 • Ultimate Control)* — `1.3x` speed, `1.4x` steering lerp. Wide body, maximum road dominance.
4. **Huracan Evo** *(Level 4 • Max Speed)* — `1.6x` speed, `1.6x` steering lerp. Bright orange aerodynamic hubris.
5. **RB19 F1** *(Bonus • God Mode)* — `1.8x` speed, `2.0x` steering lerp. A literal Formula 1 car dodging three-wheelers on a city highway.

### Traffic Obstacles
A lovingly rendered cross-section of everyday road chaos:
* 🚚 **Cargo Trucks** — Massive footprint, zero mercy.
* 🛺 **Auto Rickshaws** — Iconic green-and-yellow three-wheelers.
* 🚙 **Tempos** — Blue-cab delivery vans occupying way too much lane.
* 🚗 **Black Sedans** — Sleek, silent, and inexplicably in your way.
* 🛵 **Scooters** — Classic red Vespa silhouette; narrow enough to thread the needle.
* 🏍️ **Sports Bikes** — Thin, blue, and deceptively easy to clip if you get greedy.

---

## 🚀 Getting Started

### Prerequisites
* **Node.js & npm** (to fetch `@mediapipe/tasks-vision` WASM & JS bundles)
* **Python 3** (to run the local multi-threaded server)
* **A working webcam** and **two hands** (strictly non-negotiable)

### Installation & Launch

1. **Clone the repository:**
   ```bash
   git clone https://github.com/yathaarthj03-blip/Play-Hand-Drive.git
   cd Play-Hand-Drive
   ```

2. **Install the MediaPipe dependency:**
   ```bash
   npm install
   ```

3. **Launch the game:**
   * **On Windows (Easy Mode):** Double-click `Play_Hand_Drive.bat`. It boots `server.py` and opens `http://localhost:8000` automatically.
   * **On macOS / Linux / Terminal purists:**
     ```bash
     python server.py
     ```
     Then open [http://localhost:8000](http://localhost:8000) in your browser.

4. **Grant webcam permissions**, hold both hands up like an imaginary steering wheel until the HUD turns green, and press **START**.

---

## 🎮 Controls

| Action | Input |
| :--- | :--- |
| **Steer Left / Right** | Hold both hands in front of the webcam and tilt counter-clockwise / clockwise |
| **Start Game** | Click `START` or press `S` |
| **Replay After Crash** | Click `REPLAY` or press `R` |
| **Return to Garage** | Click `HOME` or press `ESC` |

---

## 📁 Project Structure

```text
Play-Hand-Drive/
├── index.html              # The entire game: UI, CSS, SVG assets, Canvas engine & MediaPipe tracking
├── server.py               # Multi-threaded Python HTTP server with CORS & WASM MIME types
├── Play_Hand_Drive.bat     # Windows one-click launcher
├── hand_landmarker.task    # Pre-packaged MediaPipe HandLandmarker ML model (~7.8 MB)
├── package.json            # Node manifest (@mediapipe/tasks-vision)
├── package-lock.json       # Locked dependency tree
└── README.md               # The overly eloquent document you are currently reading
```

---

*Built with questionable ergonomics, genuine trigonometry, and zero regard for your shoulder endurance. Drive responsibly.* 🏁
