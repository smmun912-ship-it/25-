from PIL import Image, ImageDraw, ImageFont
import os

FONT_REG  = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
FONT_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
OUT_DIR   = "/home/user/25-/meeting_samples"
os.makedirs(OUT_DIR, exist_ok=True)

W = 900

def load(size, bold=False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)

# ── colour palette ──────────────────────────────────────────
PALETTES = {
    "kickoff":  {"accent": (99,102,241),  "light": (238,242,255), "tag": "🚀 킥오프 미팅"},
    "standup":  {"accent": (16,185,129),  "light": (236,253,245), "tag": "⚡ 스탠드업"},
    "decision": {"accent": (245,158,11),  "light": (255,251,235), "tag": "⚖️ 의사결정 (DACI)"},
    "brain":    {"accent": (236,72,153),  "light": (253,242,248), "tag": "💡 브레인스토밍"},
    "retro":    {"accent": (139,92,246),  "light": (245,243,255), "tag": "🔄 회고"},
    "onetone":  {"accent": (14,165,233),  "light": (240,249,255), "tag": "🤝 1:1 미팅"},
}

def hex_to_rgb(r,g,b, alpha=255): return (r,g,b)

def draw_rounded_rect(draw, xy, radius, fill, outline=None, lw=2):
    x1,y1,x2,y2 = xy
    draw.rounded_rectangle([x1,y1,x2,y2], radius=radius, fill=fill,
                            outline=outline, width=lw)

def text_width(draw, text, font):
    bbox = draw.textbbox((0,0), text, font=font)
    return bbox[2] - bbox[0]

def text_height(font):
    bbox = font.getbbox("가나다")
    return bbox[3] - bbox[1]

def wrap_text(draw, text, font, max_w):
    """Simple word/char wrap."""
    lines, cur = [], ""
    for ch in text:
        test = cur + ch
        if text_width(draw, test, font) > max_w:
            if cur:
                lines.append(cur)
            cur = ch
        else:
            cur = test
    if cur:
        lines.append(cur)
    return lines

# ── shared drawing helpers ──────────────────────────────────

def section_header(draw, y, accent, label, w=W, pad=32):
    draw_rounded_rect(draw, [pad, y, w-pad, y+36], 8,
                      fill=accent+(200,) if len(accent)==3 else accent,
                      outline=None)
    draw.text((pad+12, y+8), label, font=load(14, bold=True), fill=(255,255,255))
    return y+36

def divider(draw, y, w=W, pad=32, color=(230,230,230)):
    draw.line([(pad, y), (w-pad, y)], fill=color, width=1)
    return y+1

def label_value(draw, y, label, value, light, w=W, pad=32):
    lw = 120
    draw.text((pad, y+6), label, font=load(12, bold=True), fill=(100,100,100))
    draw_rounded_rect(draw, [pad+lw, y, w-pad, y+30], 6, fill=light)
    draw.text((pad+lw+8, y+7), value, font=load(12), fill=(80,80,80))
    return y+36

def table_row(draw, y, cols, widths, x0, light_bg=False, bold=False, accent=None):
    bg = light_bg if light_bg else (250,251,254)
    h = 28
    x = x0
    for i,(text,w) in enumerate(zip(cols,widths)):
        fill = bg if not (i==0 and accent) else accent+(30,) if len(accent)==3 else accent
        draw.rectangle([x, y, x+w, y+h], fill=fill)
        draw.rectangle([x, y, x+w, y+h], outline=(220,220,228), width=1)
        clr = (60,60,60) if not bold else (40,40,40)
        draw.text((x+6, y+6), text, font=load(11, bold=bold), fill=clr)
        x += w
    return y+h

def badge(draw, x, y, text, bg, fg=(60,60,60)):
    font = load(11, bold=True)
    tw = text_width(draw, text, font)
    draw_rounded_rect(draw, [x, y, x+tw+16, y+22], 11, fill=bg)
    draw.text((x+8, y+4), text, font=font, fill=fg)
    return x+tw+24

def make_image(height=1100):
    img = Image.new("RGB", (W, height), (248,249,252))
    draw = ImageDraw.Draw(img)
    return img, draw

def save(img, key):
    path = f"{OUT_DIR}/{key}.png"
    img.save(path)
    print(f"  saved → {path}")

# ═══════════════════════════════════════════════════════════
# 1. 킥오프
# ═══════════════════════════════════════════════════════════
def make_kickoff():
    p = PALETTES["kickoff"]
    ac = p["accent"]; li = p["light"]
    img, draw = make_image(1200)

    # ── hero header ──
    draw.rectangle([0,0,W,90], fill=ac)
    draw.text((32,18), "🚀  킥오프 회의록", font=load(22, bold=True), fill=(255,255,255))
    draw.text((32,52), "고객 포털 리뉴얼 v2.0  ·  2024-01-22  ·  10:00 ~ 11:30", font=load(13), fill=(220,224,255))

    y = 106
    # ── 참석자 뱃지 ──
    draw.text((32, y), "참석자", font=load(12, bold=True), fill=(120,120,140))
    y += 22
    names = ["김민준 (PM)", "이서연 (개발 리드)", "박지원 (디자이너)", "최수아 (QA)"]
    cx = 32
    for n in names:
        cx = badge(draw, cx, y, n, li, ac)
    y += 36

    divider(draw, y); y += 12

    # ── 섹션 1: 프로젝트 개요 ──
    y = section_header(draw, y, ac, "1  프로젝트 개요")
    y += 8
    draw_rounded_rect(draw, [32, y, W-32, y+52], 8, fill=li)
    draw.text((44, y+8),  "한줄 정의", font=load(11, bold=True), fill=ac)
    draw.text((44, y+26), "기존 고객의 재구매율을 높이기 위해 모바일 최적화된 고객 포털을 2024년 Q2까지 출시한다.", font=load(12), fill=(50,50,50))
    y += 64

    # ── 섹션 2: 목표 ──
    y = section_header(draw, y, ac, "2  목표 (Goals)")
    y += 8
    goals = [
        ("모바일 전환율 현재 대비 +20%", "GA4 전환율", "2024 Q2 종료"),
        ("고객 지원 문의 -30%", "Zendesk 티켓 수", "출시 후 3개월"),
        ("페이지 로드 2초 이내", "Lighthouse 성능 점수", "스테이징 배포 시"),
    ]
    cols_w = [310, 200, 200]
    y = table_row(draw, y, ["목표","성공 지표","측정 시점"], cols_w, 32, (230,232,245), bold=True, accent=ac)
    for i,(g,m,t) in enumerate(goals):
        y = table_row(draw, y, [g,m,t], cols_w, 32, (248,249,252) if i%2==0 else (241,243,255))
    y += 12

    # ── 섹션 3: 범위 ──
    y = section_header(draw, y, ac, "3  범위 (Scope)")
    y += 8
    half = (W-64-12)//2
    draw_rounded_rect(draw, [32, y, 32+half, y+100], 8, fill=(236,253,245))
    draw.text((44, y+8),  "✅  In Scope", font=load(12, bold=True), fill=(16,185,129))
    draw.text((44, y+28), "• 모바일 반응형 UI 개발", font=load(11), fill=(30,60,40))
    draw.text((44, y+44), "• 사용자 인증 시스템 리팩토링", font=load(11), fill=(30,60,40))
    draw.text((44, y+60), "• 결제 플로우 개선", font=load(11), fill=(30,60,40))
    draw.text((44, y+76), "• 성능 최적화 (Core Web Vitals)", font=load(11), fill=(30,60,40))
    draw_rounded_rect(draw, [32+half+12, y, W-32, y+100], 8, fill=(255,245,245))
    draw.text((44+half+12, y+8),  "❌  Out of Scope", font=load(12, bold=True), fill=(239,68,68))
    draw.text((44+half+12, y+28), "• 관리자 백오피스 기능", font=load(11), fill=(80,30,30))
    draw.text((44+half+12, y+44), "• iOS/Android 네이티브 앱", font=load(11), fill=(80,30,30))
    draw.text((44+half+12, y+60), "• 레거시 API 마이그레이션", font=load(11), fill=(80,30,30))
    y += 112

    # ── 섹션 4: RACI ──
    y = section_header(draw, y, ac, "4  역할 및 책임 (RACI)")
    y += 8
    rcols = [160, 110, 280, 60]
    y = table_row(draw, y, ["이름","역할","담당 영역","R/A/C/I"], rcols, 32, (230,232,245), bold=True)
    raci_data = [
        ("김민준","PM","전체 일정 조율, 이해관계자 커뮤니케이션","A"),
        ("이서연","개발 리드","기술 아키텍처, 코드 리뷰","R"),
        ("박지원","디자이너","UI/UX 설계 및 시안","R"),
        ("최수아","QA","테스트 계획 수립 및 실행","C"),
    ]
    for i,row in enumerate(raci_data):
        y = table_row(draw, y, list(row), rcols, 32, (248,249,252) if i%2==0 else (241,243,255))
    y += 12

    # ── 섹션 5: 액션 아이템 ──
    y = section_header(draw, y, ac, "5  액션 아이템")
    y += 8
    acols = [32, 340, 100, 120, 60]
    y = table_row(draw, y, ["#","할 일","담당자","기한","상태"], acols, 32, (230,232,245), bold=True)
    ai_data = [
        ("1","프로젝트 헌장 문서 작성 후 전체 공유","김민준","2024-01-26","⬜"),
        ("2","기술 스택 선정 후 #dev 채널 공유","이서연","2024-01-28","⬜"),
        ("3","디자인 시스템 완성 일정 디자인팀 확인","박지원","2024-01-25","⬜"),
        ("4","QA 테스트 전략 초안 작성","최수아","2024-01-30","⬜"),
    ]
    for i,row in enumerate(ai_data):
        y = table_row(draw, y, list(row), acols, 32, (248,249,252) if i%2==0 else (241,243,255))
    y += 16

    img = img.crop((0, 0, W, y+20))
    save(img, "kickoff")

# ═══════════════════════════════════════════════════════════
# 2. 스탠드업
# ═══════════════════════════════════════════════════════════
def make_standup():
    p = PALETTES["standup"]
    ac = p["accent"]; li = p["light"]
    img, draw = make_image(820)

    draw.rectangle([0,0,W,90], fill=ac)
    draw.text((32,18), "⚡  스탠드업 회의록", font=load(22, bold=True), fill=(255,255,255))
    draw.text((32,52), "2024-01-22 (월)  ·  09:00 ~ 09:13  ·  진행자: 김민준", font=load(13), fill=(200,255,235))

    y = 106
    draw.text((32, y), "참석자", font=load(12, bold=True), fill=(80,100,90))
    y += 22
    names = ["김민준", "이서연", "박지원", "최수아", "정현우"]
    cx = 32
    for n in names:
        cx = badge(draw, cx, y, n, li, ac)
    y += 36
    divider(draw, y); y += 12

    # 팀원별 업데이트
    y = section_header(draw, y, ac, "1  팀원별 업데이트")
    y += 8
    ucols = [100, 230, 230, 200]
    y = table_row(draw, y, ["이름","어제 완료","오늘 계획","블로커"], ucols, 32, (210,245,230), bold=True)
    updates = [
        ("김민준","기획서 1차 작성 완료","디자인팀 킥오프 준비","없음"),
        ("이서연","DB 스키마 설계","API 명세 작성","⚠️ 인증 방식 미확정"),
        ("박지원","컴포넌트 라이브러리 조사","메인 화면 와이어프레임","없음"),
        ("최수아","QA 체크리스트 초안","팀 리뷰 진행","없음"),
        ("정현우","CI 파이프라인 설정","스테이징 서버 구성","없음"),
    ]
    for i, row in enumerate(updates):
        bg = (248,252,250) if i%2==0 else li
        y = table_row(draw, y, list(row), ucols, 32, bg)
    y += 12

    # 블로커
    y = section_header(draw, y, ac, "2  블로커 처리")
    y += 8
    draw_rounded_rect(draw, [32, y, W-32, y+68], 8, fill=(255,251,235))
    draw.rectangle([32, y, 36, y+68], fill=(245,158,11))
    draw.text((48, y+8),  "⚠️  OAuth 2.0 vs JWT 인증 방식 미확정", font=load(13, bold=True), fill=(146,64,14))
    draw.text((48, y+30), "영향: 이서연 (API 명세 작업 블로킹)    해결 담당: 김민준    기한: 오늘 오후 3시", font=load(11), fill=(100,70,20))
    draw.text((48, y+48), "→ 스탠드업 종료 후 이서연·김민준 15분 별도 논의 예정", font=load(11), fill=(120,90,40))
    y += 80

    # 공지 & 주차
    y = section_header(draw, y, ac, "3  공지 사항  &  주차 사항 (Parking Lot)")
    y += 8
    half = (W-64-12)//2
    draw_rounded_rect(draw, [32, y, 32+half, y+76], 8, fill=li)
    draw.text((44, y+8),  "📢  공지 사항", font=load(12, bold=True), fill=ac)
    draw.text((44, y+28), "• 내일 오전 10시 전사 올핸즈 미팅", font=load(11), fill=(40,80,60))
    draw.text((44, y+44), "• 금요일 스탠드업 비동기로 대체", font=load(11), fill=(40,80,60))
    draw.text((44, y+60), "• 다음 주 스프린트 리뷰 수요일 오후 2시", font=load(11), fill=(40,80,60))
    draw_rounded_rect(draw, [32+half+12, y, W-32, y+76], 8, fill=(255,251,235))
    draw.text((44+half+12, y+8),  "🅿️  주차 사항", font=load(12, bold=True), fill=(180,120,0))
    draw.text((44+half+12, y+28), "• 코드 리뷰 프로세스 개선 방안", font=load(11), fill=(100,70,10))
    draw.text((44+half+12, y+44), "  → 별도 미팅 필요 (이서연 예약 요청)", font=load(11), fill=(130,90,20))
    y += 88

    # 비동기 포맷
    y = section_header(draw, y, (100,116,139), "비동기 업데이트 예시  (원격 팀용)")
    y += 8
    draw_rounded_rect(draw, [32, y, W-32, y+90], 8, fill=(248,250,252))
    draw.rectangle([32, y, 36, y+90], fill=(100,116,139))
    draw.text((48, y+10), "📅  2024-01-22 스탠드업  |  이서연", font=load(12, bold=True), fill=(50,60,80))
    draw.text((48, y+32), "✅  어제:  DB 스키마 설계 완료, ERD 문서 #dev 채널 공유", font=load(11), fill=(30,80,50))
    draw.text((48, y+50), "▶️  오늘:  결제 API 명세 초안 작성 시작", font=load(11), fill=(30,50,80))
    draw.text((48, y+68), "🚧  블로커:  인증 방식 결정 필요 → 김민준에게 확인 요청", font=load(11), fill=(160,60,0))
    y += 102
    y += 16
    img = img.crop((0,0,W,y))
    save(img, "standup")

# ═══════════════════════════════════════════════════════════
# 3. 의사결정
# ═══════════════════════════════════════════════════════════
def make_decision():
    p = PALETTES["decision"]
    ac = p["accent"]; li = p["light"]
    img, draw = make_image(1100)

    draw.rectangle([0,0,W,90], fill=ac)
    draw.text((32,18), "⚖️  의사결정 회의록  (DACI)", font=load(22, bold=True), fill=(255,255,255))
    draw.text((32,52), "백엔드 언어 선택  ·  2024-01-22  ·  14:00 ~ 15:20", font=load(13), fill=(255,245,200))

    y = 106
    # DACI 역할 카드
    y = section_header(draw, y, ac, "DACI 역할 배정")
    y += 8
    daci = [
        ("D","Driver","김민준","의사결정 프로세스 주도 및 정보 수집",(255,243,224),(239,108,0)),
        ("A","Approver","박 CTO","최종 결정권자 (1인)",(232,245,233),(46,125,50)),
        ("C","Contributors","이서연, 정현우","기술 전문 의견 제공 (투표권 없음)",(227,242,253),(25,118,210)),
        ("I","Informed","디자인팀, 마케팅팀","결정 후 공유 수신",(252,228,236),(194,24,91)),
    ]
    cols_d = [36, 100, 130, 130, 310]
    y = table_row(draw, y, ["","구분","이름","역할","설명"], cols_d, 32, (230,232,240), bold=True)
    for i,(letter,role,name,desc,bg,clr) in enumerate(daci):
        x = 32
        # letter cell
        draw.rectangle([x, y, x+36, y+28], fill=bg, outline=(220,220,220))
        draw.text((x+10, y+6), letter, font=load(14, bold=True), fill=clr)
        x+=36
        for w, text in zip(cols_d[1:], [role, name, "", desc]):
            draw.rectangle([x, y, x+w, y+28], fill=bg, outline=(220,220,220))
            draw.text((x+6, y+7), text, font=load(11), fill=(50,50,50))
            x += w
        # name was empty — redraw
        draw.rectangle([32+36+100, y, 32+36+100+130, y+28], fill=bg, outline=(220,220,220))
        draw.text((32+36+100+6, y+7), name, font=load(11, bold=True), fill=clr)
        y += 28
    y += 12

    # 배경
    y = section_header(draw, y, ac, "1  배경 및 결정 범위")
    y += 8
    draw_rounded_rect(draw, [32, y, W-32, y+70], 8, fill=li)
    draw.text((44, y+8),  "왜 필요한가:", font=load(11, bold=True), fill=ac)
    draw.text((44, y+24), "트래픽이 전월 대비 3배 증가하면서 Python 서버 응답 지연이 p99 기준 SLA(500ms)를 초과하기 시작함.", font=load(11), fill=(60,60,60))
    draw.text((44, y+40), "결정할 것:", font=load(11, bold=True), fill=ac)
    draw.text((132, y+40), "새 마이크로서비스의 백엔드 언어 및 프레임워크 선택", font=load(11), fill=(60,60,60))
    draw.text((44, y+56), "결정 기한:", font=load(11, bold=True), fill=ac)
    draw.text((132, y+56), "2024-01-24 (3일 내 결정)", font=load(11), fill=(60,60,60))
    y += 82

    # 옵션
    y = section_header(draw, y, ac, "2  검토한 옵션")
    y += 8
    ocols = [100, 220, 220, 100, 68]
    y = table_row(draw, y, ["옵션","장점","단점","예상 노력","비고"], ocols, 32, (230,232,240), bold=True)
    options = [
        ("Node.js","팀 숙련도 ↑, 에코시스템 풍부, 채용 용이","CPU 집약 작업 성능 한계","낮음","현재 프론트엔드와 언어 통일"),
        ("Go","고성능, 동시성 우수, 낮은 메모리","팀 학습 곡선, 채용 어려움","높음","장기 성능 최적"),
        ("현상 유지 Python","변경 불필요","SLA 미달 지속, 스케일 한계","없음","권장 안 함"),
    ]
    for i, row in enumerate(options):
        bg = (248,249,252) if i%2==0 else li
        y = table_row(draw, y, list(row), ocols, 32, bg)
    y += 12

    # 최종 결정
    y = section_header(draw, y, ac, "3  최종 결정  ★ 핵심 섹션")
    y += 8
    draw_rounded_rect(draw, [32, y, W-32, y+130], 10, fill=li, outline=ac, lw=2)
    draw.rectangle([32, y, 38, y+130], fill=ac)
    fields = [
        ("결정",    "Node.js + Fastify 프레임워크 채택"),
        ("근거",    "6개월 내 출시 일정 고려 시 팀 숙련도가 핵심 변수. Go의 성능 우위가 현 트래픽에서 충분히 발현되지 않음."),
        ("포기한 것","장기 성능 최적화 잠재력 (Go 대비 약 30~40% 처리량 차이)"),
        ("결정자",  "박 CTO  ·  2024-01-22"),
        ("재검토 조건","월 요청 수 500만 초과 또는 p99 응답 > 200ms 2주 지속 시"),
    ]
    fy = y+8
    for lbl, val in fields:
        draw.text((48, fy), lbl+":", font=load(11, bold=True), fill=ac)
        draw.text((130, fy), val, font=load(11), fill=(50,50,50))
        fy += 22
    y += 142

    # 액션
    y = section_header(draw, y, ac, "4  후속 액션 아이템")
    y += 8
    acols = [320, 120, 140, 60]
    y = table_row(draw, y, ["할 일","담당자","기한","상태"], acols, 32, (230,232,240), bold=True)
    ais = [
        ("결정 내용 전체 팀 슬랙·Informed 공유","김민준","오늘 중","⬜"),
        ("Node.js Fastify 보일러플레이트 셋업","이서연","2024-01-26","⬜"),
        ("성능 벤치마크 기준 문서 작성","정현우","2024-01-28","⬜"),
    ]
    for i,row in enumerate(ais):
        y = table_row(draw, y, list(row), acols, 32, (248,249,252) if i%2==0 else li)
    y += 20
    img = img.crop((0,0,W,y))
    save(img, "decision")

# ═══════════════════════════════════════════════════════════
# 4. 브레인스토밍
# ═══════════════════════════════════════════════════════════
def make_brain():
    p = PALETTES["brain"]
    ac = p["accent"]; li = p["light"]
    img, draw = make_image(1050)

    draw.rectangle([0,0,W,90], fill=ac)
    draw.text((32,18), "💡  브레인스토밍 / 아이디에이션", font=load(22, bold=True), fill=(255,255,255))
    draw.text((32,52), "신규 사용자 온보딩 개선  ·  2024-01-23  ·  13:00 ~ 14:30", font=load(13), fill=(255,215,240))

    y = 106
    names = ["김민준 (퍼실리테이터)", "이서연", "박지원", "최수아", "정현우"]
    cx = 32
    for n in names:
        cx = badge(draw, cx, y, n, li, ac)
    y += 36
    divider(draw, y); y += 12

    # HMW
    y = section_header(draw, y, ac, "1  HMW 문제 정의")
    y += 8
    draw_rounded_rect(draw, [32, y, W-32, y+56], 10, fill=li, outline=ac, lw=2)
    draw.text((44, y+8),  "🎯  HMW 질문", font=load(12, bold=True), fill=ac)
    draw.text((44, y+28), '"우리는 어떻게 하면 신규 사용자가 가입 후 첫 7일 안에 핵심 기능을 자연스럽게 사용하도록 도울 수 있을까?"', font=load(12), fill=(70,20,60))
    y += 68

    # 그라운드 룰
    y = section_header(draw, y, ac, "2  그라운드 룰")
    y += 8
    rules = ["🚫 발산 단계 비판 금지","📈 양 우선 (질보다 수)","🔗 타인 아이디어 위에 쌓기","🌈 엉뚱한 아이디어 환영","⏱ 타이머 준수"]
    cx = 32
    rule_colors = [((255,236,240),(180,0,60)),((236,253,245),(0,120,60)),((235,245,255),(0,80,180)),((255,250,235),(130,80,0)),((245,240,255),(90,20,160))]
    for (rule,(rbg,rfc)) in zip(rules, rule_colors):
        font = load(11)
        tw = text_width(draw, rule, font)
        draw_rounded_rect(draw, [cx, y, cx+tw+16, y+24], 12, fill=rbg)
        draw.text((cx+8, y+5), rule, font=font, fill=rfc)
        cx += tw + 24
        if cx > W-160:
            cx = 32; y += 30
    y += 36

    # 아이디어 발산
    y = section_header(draw, y, ac, "3  아이디어 발산  (타이머 20분  ·  총 14개 수집)")
    y += 8
    ideas = [
        ("1","인터랙티브 튜토리얼 자동 시작","이서연"),
        ("2","가입 직후 목표 선택 개인화 화면","박지원"),
        ("3","핵심 기능 사용 시 배지/포인트 게이미피케이션","정현우"),
        ("4","진행률 표시 온보딩 체크리스트","김민준"),
        ("5","컨텍스트 툴팁 (첫 방문 시 자동 표시)","최수아"),
        ("6","3분 완성 데모 영상 (스킵 가능)","이서연"),
        ("7","AI가 사용자 행동 보고 다음 단계 추천","박지원"),
        ("...",  "(총 14개 수집)","—"),
    ]
    icols = [36, 460, 120]
    y = table_row(draw, y, ["#","아이디어","제안자"], icols, 32, (230,220,240), bold=True)
    for i,row in enumerate(ideas):
        bg = (252,248,255) if i%2==0 else (245,240,255)
        y = table_row(draw, y, list(row), icols, 32, bg)
    y += 12

    # 우선순위
    y = section_header(draw, y, ac, "4  수렴  —  우선순위 Top 3  (임팩트 × 노력 매트릭스)")
    y += 8
    pcols = [36, 320, 80, 100, 80, 80]
    y = table_row(draw, y, ["순위","아이디어","임팩트","구현 난이도","투표","다음 단계"], pcols, 32, (230,220,240), bold=True)
    priorities = [
        ("🥇","인터랙티브 튜토리얼 자동 시작","상","중","⭐⭐⭐","프로토타입 제작"),
        ("🥈","목표 선택 개인화 화면","상","하","⭐⭐","기획서 작성"),
        ("🥉","온보딩 체크리스트 + 진행률","중","하","⭐⭐","디자인 시안"),
    ]
    clrs = [(255,250,235),(250,255,250),(248,245,255)]
    for i,row in enumerate(priorities):
        y = table_row(draw, y, list(row), pcols, 32, clrs[i])
    y += 12

    # 다음 단계
    y = section_header(draw, y, ac, "5  다음 단계  &  주차 아이디어")
    y += 8
    half = (W-64-12)//2
    draw_rounded_rect(draw, [32, y, 32+half, y+80], 8, fill=li)
    draw.text((44, y+8), "🚀  액션 아이템", font=load(12, bold=True), fill=ac)
    draw.text((44, y+28), "이서연  ·  인터랙티브 튜토리얼 프로토타입  ·  1/30", font=load(11), fill=(80,20,70))
    draw.text((44, y+46), "박지원  ·  목표 선택 화면 기획서  ·  1/28", font=load(11), fill=(80,20,70))
    draw.text((44, y+64), "김민준  ·  A/B 테스트 계획 수립  ·  2/2", font=load(11), fill=(80,20,70))
    draw_rounded_rect(draw, [32+half+12, y, W-32, y+80], 8, fill=(248,250,252))
    draw.text((44+half+12, y+8), "🅿️  주차 아이디어", font=load(12, bold=True), fill=(120,120,140))
    draw.text((44+half+12, y+28), "• 소셜 인증(구글/카카오) 간소화", font=load(11), fill=(80,80,100))
    draw.text((44+half+12, y+46), "• 온보딩 이탈 사용자 재참여 이메일 시리즈", font=load(11), fill=(80,80,100))
    y += 92
    y += 16
    img = img.crop((0,0,W,y))
    save(img, "brain")

# ═══════════════════════════════════════════════════════════
# 5. 회고
# ═══════════════════════════════════════════════════════════
def make_retro():
    p = PALETTES["retro"]
    ac = p["accent"]; li = p["light"]
    img, draw = make_image(1050)

    draw.rectangle([0,0,W,90], fill=ac)
    draw.text((32,18), "🔄  회고 (Retrospective)", font=load(22, bold=True), fill=(255,255,255))
    draw.text((32,52), "Sprint 8  ·  2024-01-19  ·  포맷: Start / Stop / Continue", font=load(13), fill=(230,215,255))

    y = 106
    names = ["김민준 (퍼실리테이터)", "이서연", "박지원", "최수아", "정현우"]
    cx = 32
    for n in names:
        cx = badge(draw, cx, y, n, li, ac)
    y += 36
    divider(draw, y); y += 12

    # 지난 액션 리뷰
    y = section_header(draw, y, ac, "0  지난 회고 액션 아이템 리뷰  (시작 필수!)")
    y += 8
    rcols = [340, 100, 100, 180]
    y = table_row(draw, y, ["액션 아이템","담당자","완료 여부","코멘트"], rcols, 32, (220,215,245), bold=True)
    prev = [
        ("PR 리뷰 응답 SLA 1일 도입","이서연","✅ 완료","첫 주 준수율 85%"),
        ("스탠드업 시간 15분으로 단축","김민준","🔄 진행 중","평균 20분으로 개선 중"),
        ("배포 자동화 파이프라인 구축","정현우","✅ 완료","스테이징 배포 시간 60% 단축"),
    ]
    for i,row in enumerate(prev):
        y = table_row(draw, y, list(row), rcols, 32, (248,246,255) if i%2==0 else li)
    y += 12

    # 체크인
    y = section_header(draw, y, ac, "1  분위기 체크인")
    y += 8
    draw_rounded_rect(draw, [32, y, W-32, y+48], 8, fill=li)
    ci_data = [("김민준","😊 7/10 — 성과 나쁘지 않은 스프린트"), ("이서연","😤 5/10 — 기술 부채가 누적되는 느낌"), ("박지원","😌 8/10 — 디자인 진행 순조로움"), ("최수아","😐 6/10 — QA 자동화 더 필요"), ("정현우","🙂 7/10 — 배포 자동화 완성 뿌듯")]
    ci_x = 44
    for i, (name, mood) in enumerate(ci_data):
        col = ci_x + (i % 3) * 270
        row_y = y + 8 + (i//3)*24
        draw.text((col, row_y), f"• {name}: {mood}", font=load(11), fill=(70,40,130))
    y += 60

    # Start / Stop / Continue
    y = section_header(draw, y, ac, "2  Start / Stop / Continue")
    y += 8
    col_w = (W - 64 - 20) // 3
    sections = [
        ("▶️  Start (시작할 것)", (236,253,245), (16,185,129),
         ["코드 리뷰 체크리스트 도입\n(현재 기준 불명확)", "스탠드업 전날 안건 슬랙\n공유 (준비 시간 단축)", "스프린트 목표를 팀 전체가\n볼 수 있는 대시보드 게시"]),
        ("⏹  Stop (멈출 것)", (255,245,245), (239,68,68),
         ["스탠드업 중 15분 초과\n기술 토론", "리뷰 없는 직접 main\n브랜치 커밋", "마감 전날 대규모\n코드 변경"]),
        ("✅  Continue (계속할 것)", (238,242,255), (99,102,241),
         ["스프린트 종료 후\n팀 회식", "주간 기술 공유 세션\n(매주 목 4시)", "팀원 간 페어 프로그래밍\n자율 진행"]),
    ]
    col_y = y
    max_h = 0
    xs = [32, 32+col_w+10, 32+(col_w+10)*2]
    heights = []
    for k, (title, bg, tc, items) in enumerate(sections):
        x0 = xs[k]
        card_h = 28 + len(items)*58 + 12
        draw_rounded_rect(draw, [x0, col_y, x0+col_w, col_y+card_h], 8, fill=bg, outline=(220,220,228))
        draw.text((x0+8, col_y+8), title, font=load(12, bold=True), fill=tc)
        for j, item in enumerate(items):
            iy = col_y + 32 + j*58
            draw_rounded_rect(draw, [x0+8, iy, x0+col_w-8, iy+50], 6, fill=(255,255,255), outline=(220,220,228))
            lines = item.split("\n")
            for li_n, line in enumerate(lines):
                draw.text((x0+16, iy+8+li_n*18), line, font=load(11), fill=(50,50,60))
        heights.append(card_h)
    y = col_y + max(heights) + 12

    # 액션
    y = section_header(draw, y, ac, "3  다음 스프린트 액션 아이템  (최대 3개)")
    y += 8
    acols = [320, 100, 160, 140]
    y = table_row(draw, y, ["액션","담당자","기한","성공 기준"], acols, 32, (220,215,245), bold=True)
    ais = [
        ("PR 리뷰 체크리스트 문서 작성 후 팀 공유","이서연","Sprint 9 3일차","전원 확인 체크"),
        ("스탠드업 안건 전날 오후 5시까지 공유","전원","Sprint 9 시작일","준수율 80% 이상"),
        ("스탠드업 타이머 15분 도입 및 진행자 지정","김민준","Sprint 9 1일차","15분 준수율 측정"),
    ]
    for i,row in enumerate(ais):
        y = table_row(draw, y, list(row), acols, 32, (248,246,255) if i%2==0 else li)
    y += 20
    img = img.crop((0,0,W,y))
    save(img, "retro")

# ═══════════════════════════════════════════════════════════
# 6. 1:1 미팅
# ═══════════════════════════════════════════════════════════
def make_onetone():
    p = PALETTES["onetone"]
    ac = p["accent"]; li = p["light"]
    img, draw = make_image(1150)

    draw.rectangle([0,0,W,90], fill=ac)
    draw.text((32,18), "🤝  1:1 미팅 노트", font=load(22, bold=True), fill=(255,255,255))
    draw.text((32,52), "매니저: 김민준  ·  팀원: 이서연  ·  2024-01-22  ·  15:00 ~ 15:45", font=load(13), fill=(200,240,255))

    y = 106
    y = label_value(draw, y, "이전 미팅", "2024-01-15", li)
    divider(draw, y); y += 12

    # 지난 액션
    y = section_header(draw, y, ac, "0  이전 액션 아이템 리뷰")
    y += 8
    rcols = [330, 100, 110, 180]
    y = table_row(draw, y, ["액션 아이템","담당자","완료 여부","코멘트"], rcols, 32, (200,235,255), bold=True)
    prev = [
        ("발표 스킬 향상 사내 스터디 신청","이서연","✅ 완료","2월 첫째 주 시작"),
        ("팀 기술 공유 세션 일정 확정 및 캘린더 공유","김민준","🔄 진행 중","다음 주까지 완료 예정"),
    ]
    for i,row in enumerate(prev):
        y = table_row(draw, y, list(row), rcols, 32, (245,252,255) if i%2==0 else li)
    y += 12

    # 체크인
    y = section_header(draw, y, ac, "1  체크인")
    y += 8
    draw_rounded_rect(draw, [32, y, W-32, y+44], 8, fill=li)
    draw.text((44, y+8), "에너지 레벨:", font=load(12, bold=True), fill=ac)
    draw.text((148, y+8), "7/10  —  집중은 잘 되는데 기술 부채 때문에 약간 스트레스", font=load(12), fill=(40,80,100))
    draw.text((44, y+28), "근황 한마디:", font=load(12, bold=True), fill=ac)
    draw.text((148, y+28), "주말에 새로운 프레임워크 공부함, 코드 개선에 써보고 싶음", font=load(12), fill=(40,80,100))
    y += 56

    # 팀원 안건
    y = section_header(draw, y, ac, "2  팀원 안건  (이서연이 작성 — 미팅 24시간 전)")
    y += 8
    icols = [340, 130, 170]
    y = table_row(draw, y, ["주제","원하는 것","결론"], icols, 32, (200,235,255), bold=True)
    items = [
        ("현 스프린트 기술 부채 심각도와 대응 계획","의견 요청 + 결정","다음 스프린트 20% 기술 부채 할당 합의"),
        ("코드 리뷰 피드백 톤 개선 제안","단순 공유","팀 차원 논의 위해 회고 안건에 추가"),
        ("Node.js → TypeScript 전환 가능 여부 검토","정보 요청","Q2 계획에 포함, 이서연이 PoC 진행"),
    ]
    for i,row in enumerate(items):
        y = table_row(draw, y, list(row), icols, 32, (245,252,255) if i%2==0 else li)
    y += 12

    # 돌아보기
    y = section_header(draw, y, ac, "3  돌아보기 (Looking Back)")
    y += 8
    third = (W-64-20)//3
    back_data = [
        ("🏆  잘 된 것", (236,253,245), (16,185,129),
         ["DB 스키마 설계 예상보다 빠르게 완료", "PR 리뷰 응답 시간 개선", "신기술 스터디 꾸준히 참여"]),
        ("🌊  어려웠던 것", (255,245,245), (239,68,68),
         ["기술 부채로 인한 개발 속도 저하", "요구사항 변경이 잦아 계획 수정 반복", "집중 시간 확보 어려움 (잦은 슬랙 알림)"]),
        ("💡  배운 것", (238,242,255), (99,102,241),
         ["Fastify 성능 최적화 기법", "복잡한 요구사항은 PRD 먼저 작성해야 함", "데이터 모델링 early review 중요성"]),
    ]
    max_h = 0
    bxs = [32, 32+third+10, 32+(third+10)*2]
    bheights = []
    for k, (title, bg, tc, items2) in enumerate(back_data):
        x0 = bxs[k]
        card_h = 26 + len(items2)*22 + 12
        draw_rounded_rect(draw, [x0, y, x0+third, y+card_h], 8, fill=bg, outline=(220,220,228))
        draw.text((x0+8, y+7), title, font=load(12, bold=True), fill=tc)
        for j, item in enumerate(items2):
            draw.text((x0+8, y+28+j*22), f"• {item}", font=load(10), fill=(50,50,70))
        bheights.append(card_h)
    y += max(bheights)+12

    # 피드백
    y = section_header(draw, y, ac, "4  피드백 교환")
    y += 8
    half2 = (W-64-12)//2
    draw_rounded_rect(draw, [32, y, 32+half2, y+90], 8, fill=(240,249,255), outline=(147,197,253))
    draw.text((44, y+8), "📤  매니저 → 팀원", font=load(12, bold=True), fill=ac)
    draw.text((44, y+28), "잘하는 것: API 설계 품질이 높고 문서화가 꼼꼼함.", font=load(11), fill=(20,60,100))
    draw.text((44, y+46), "           팀원 질문에 항상 친절하게 응답해줌.", font=load(11), fill=(20,60,100))
    draw.text((44, y+64), "성장 제안: PR 설명란에 변경 이유를 한 줄 더 추가하면", font=load(11), fill=(20,60,100))
    draw.text((44, y+80), "           리뷰어 맥락 이해에 도움이 될 것 같음.", font=load(11), fill=(20,60,100))

    draw_rounded_rect(draw, [32+half2+12, y, W-32, y+90], 8, fill=(245,240,255), outline=(196,181,253))
    draw.text((44+half2+12, y+8), "📥  팀원 → 매니저", font=load(12, bold=True), fill=(139,92,246))
    draw.text((44+half2+12, y+28), "감사한 것: 기술 부채 이슈를 진지하게 들어줘서 고마움.", font=load(11), fill=(70,20,130))
    draw.text((44+half2+12, y+46), "더 필요한 것: 기획 변경 시 개발팀에게 최소 3일 전", font=load(11), fill=(70,20,130))
    draw.text((44+half2+12, y+64), "              사전 공유가 이루어졌으면 함.", font=load(11), fill=(70,20,130))
    y += 102

    # 액션
    y = section_header(draw, y, ac, "5  액션 아이템")
    y += 8
    acols = [360, 100, 140, 60]
    y = table_row(draw, y, ["할 일","담당자","기한","상태"], acols, 32, (200,235,255), bold=True)
    ais = [
        ("TypeScript 전환 가능성 PoC 진행 후 공유","이서연","2024-02-02","⬜"),
        ("기술 부채 리스트 정리 후 우선순위 공유","이서연","2024-01-26","⬜"),
        ("기술 공유 세션 캘린더 초대 발송","김민준","2024-01-24","⬜"),
        ("기획 변경 사전 공유 프로세스 팀 논의 요청","김민준","2024-01-25","⬜"),
    ]
    for i,row in enumerate(ais):
        y = table_row(draw, y, list(row), acols, 32, (245,252,255) if i%2==0 else li)
    y += 20
    img = img.crop((0,0,W,y))
    save(img, "onetone")

# ── run all ──────────────────────────────────────────────────
print("이미지 생성 시작...")
make_kickoff()
make_standup()
make_decision()
make_brain()
make_retro()
make_onetone()
print("완료!")
