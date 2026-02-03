# 좌표계 가이드 (Coordinate System Guide)

## Cytoscape.js 좌표계

### 기본 좌표계
```
(0, 0) ────────────→ X축 (오른쪽으로 증가)
  │
  │
  │
  ↓
 Y축
(아래로 증가)
```

- **원점 (0, 0)**: 캔버스의 왼쪽 위 모서리
- **X축**: 왼쪽 → 오른쪽 (증가)
- **Y축**: 위 → 아래 (증가)
- **단위**: 픽셀 (px)

---

## 계층별 좌표 시스템

### 1️⃣ Subsystem (최상위 노드)
**절대 좌표 사용**

```yaml
ISP_TOP:
  position: {x: 400, y: 600}   # 캔버스 기준 절대 좌표
  
DISP_TOP:
  position: {x: 1500, y: 600}  # 캔버스 기준 절대 좌표
```

- Subsystem은 캔버스 전체를 기준으로 배치
- `x: 400`은 왼쪽에서 400px
- `y: 600`은 위에서 600px

**권장 간격:**
- Subsystem 간 최소 간격: 1100px 이상 (Subsystem 폭이 900px이므로)

---

### 2️⃣ IP (Subsystem 내부 노드)
**Subsystem 중심 기준 상대 좌표**

```yaml
ISP_TOP:
  position: {x: 400, y: 600}
  ips:
    CSIS:
      position: {x: 350, y: 300}   # ISP_TOP 중심 기준
    BYRP:
      position: {x: 350, y: 1000}  # ISP_TOP 중심 기준
    RGBP:
      position: {x: 350, y: 1700}  # ISP_TOP 중심 기준
```

- IP 좌표는 **부모 Subsystem의 중심**을 (0, 0)으로 하는 상대 좌표
- 실제 화면 위치 = Subsystem 위치 + IP 상대 위치

**권장 간격:**
- IP 간 세로 간격: 700px 이상 (IP 높이가 280px이므로)
- IP 가로 위치: 중앙 정렬 권장 (x: 350 정도)

---

### 3️⃣ Module (IP 내부 노드)
**IP 중심 기준 상대 좌표**

```yaml
CSIS:
  position: {x: 350, y: 300}
  modules:
    - name: DC-PHY
      position: {x: 80, y: 100}    # CSIS 중심 기준
    - name: CSIS LINK
      position: {x: 230, y: 100}   # CSIS 중심 기준
    - name: CSIS cout
      position: {x: 380, y: 100}   # CSIS 중심 기준
```

- Module 좌표는 **부모 IP의 중심**을 (0, 0)으로 하는 상대 좌표
- 가로로 배치 권장

**권장 간격:**
- Module 간 가로 간격: 150px
- Module 세로 위치: 중앙 정렬 (y: 100 정도)

---

## 노드 크기 참고

### Level별 크기 (단위: px)

**Subsystem:**
- Level 1 (collapsed): 200 × 120
- Level 2/3 (expanded): 900 × 2400

**IP:**
- 550 × 280

**Module:**
- 80 × 60

---

## 예제: 겹치지 않는 배치

```yaml
subsystems:
  ISP_TOP:
    position: {x: 400, y: 600}      # 첫 번째 Subsystem
    ips:
      CSIS:
        position: {x: 350, y: 300}   # 맨 위
      BYRP:
        position: {x: 350, y: 1000}  # +700px (중간)
      RGBP:
        position: {x: 350, y: 1700}  # +700px (맨 아래)
  
  DISP_TOP:
    position: {x: 1500, y: 600}     # +1100px (겹치지 않음)
    ips:
      DPU:
        position: {x: 350, y: 300}
      DSI:
        position: {x: 350, y: 1000}
```

---

## 디버깅 팁

1. **Subsystem이 겹칠 때:**
   - Subsystem 간 X 좌표 차이를 최소 1100px 이상으로

2. **IP가 겹칠 때:**
   - IP 간 Y 좌표 차이를 최소 700px 이상으로

3. **Module이 겹칠 때:**
   - Module 간 X 좌표 차이를 최소 150px로
   
4. **화면 밖으로 나갈 때:**
   - Canvas 크기: 기본 900px (높이)
   - 노드가 많으면 Y 좌표를 더 작게 시작
