import streamlit as st
import pandas as pd
import random
import time
import base64

# --- 1. 页面配置与 UI 升级 ---
st.set_page_config(page_title="21点分析师 V19.0 - Vegas Elite", layout="wide")

# 模拟金币音效播放函数
def play_coin_sound():
    audio_html = """
        <audio autoplay>
            <source src="https://assets.mixkit.co/active_storage/sfx/2017/2017-preview.mp3" type="audio/mpeg">
        </audio>
    """
    st.markdown(audio_html, unsafe_allow_html=True)

# 注入增强版 CSS
st.markdown("""
    <style>
    html, body, [class*="css"] {
        font-family: "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
    }
    .stApp { background-color: #0d1117; color: #c9d1d9; }
    @keyframes flash-red {
        0% { color: #ff4b4b; text-shadow: 0 0 5px #ff4b4b; }
        50% { color: #ffffff; text-shadow: 0 0 20px #ff4b4b; }
        100% { color: #ff4b4b; text-shadow: 0 0 5px #ff4b4b; }
    }
    .high-tc { animation: flash-red 0.8s infinite; font-weight: bold; font-size: 1.5rem; }
    .stButton>button { 
        width: 100%; border-radius: 8px; font-weight: bold; height: 3.5em; 
        transition: all 0.2s; background: #161b22; border: 1px solid #30363d;
    }
    .stButton>button:hover { border-color: #00ffcc; color: #00ffcc; transform: scale(1.02); }
    .stButton>button:active { background: #00ffcc !important; color: black !important; }
    .card-display { 
        font-size: 1.4rem; font-weight: bold; color: #00ffcc; background: #010409; 
        padding: 10px 15px; border-radius: 8px; display: inline-block; 
        margin: 4px; border: 1px solid #00ffcc; box-shadow: 0 0 12px rgba(0,255,204,0.2);
        animation: cardAppear 0.3s ease-out;
    }
    @keyframes cardAppear { 0% { transform: translateY(15px); opacity: 0; } 100% { transform: translateY(0); opacity: 1; } }
    .dealer-zone { background: rgba(255, 75, 75, 0.05); padding: 18px; border-radius: 12px; border: 1px dashed #ff4b4b77; margin-bottom: 15px; }
    .player-zone { background: rgba(0, 255, 204, 0.05); padding: 18px; border-radius: 12px; border: 1px dashed #00ffcc77; margin-bottom: 15px; }
    .monte-carlo-box { 
        background: linear-gradient(135deg, #1e3a8a 0%, #1e1b4b 100%); 
        padding: 20px; border-radius: 12px; color: white; border: 1px solid #3b82f6;
        margin: 15px 0;
    }
    .tips-box {
        background: rgba(0, 255, 204, 0.1); border-left: 5px solid #00ffcc;
        padding: 15px; border-radius: 0 10px 10px 0; margin: 10px 0; font-size: 0.9rem;
    }
    .custom-marquee { color: #ffbb00; font-family: 'Courier New', monospace; font-size: 0.85rem; padding: 10px 0; }
    .rank-card {
        padding: 10px; border-radius: 5px; text-align: center; margin-bottom: 10px; 
        font-weight: 900; font-family: 'Georgia', serif;
        border: 1px solid; letter-spacing: 1px;
        text-transform: uppercase;
    }
    .membership-list {
        font-family: 'Times New Roman', serif;
        font-size: 1.1rem;
        line-height: 2;
    }
    .rank-text {
        font-weight: bold;
        padding: 2px 8px;
        border-radius: 4px;
        margin-right: 5px;
        box-shadow: 0 0 5px rgba(255,255,255,0.1);
    }
    .help-box { background: rgba(255,255,255,0.02); padding: 25px; border-radius: 15px; border: 1px solid #30363d; margin-top: 20px; }
    .data-insight {
        background: rgba(0, 255, 204, 0.1);
        border: 1px solid #00ffcc;
        padding: 10px;
        border-radius: 5px;
        margin-bottom: 10px;
        font-size: 0.9rem;
    }
    </style>
    """, unsafe_allow_html=True)

# --- 2. 状态初始化 ---
if 'page' not in st.session_state: st.session_state.page = "主页面"
if 'gift_claimed' not in st.session_state: st.session_state.gift_claimed = True
if 'first_visit' not in st.session_state: st.session_state.first_visit = True

if 'mon_data' not in st.session_state:
    st.session_state.mon_data = {
        'rc': 0, 'cards_seen': 0, 'decks': 6, 'my_seat': 0, 'num_seats': 3,
        'dealer_hand': [], 'player_hands': {i: [] for i in range(7)},
        'counts': {k: 0 for k in [str(i) for i in range(2,10)] + ['10/J/Q/K', 'A']}
    }
if 'sim_data' not in st.session_state:
    st.session_state.sim_data = {
        'bankroll': 0.0, 
        'history': [0.0], 
        'rc': 0, 'cards_seen': 0, 'decks': 6,
        'active': False, 'dealer_drawing': False, 'current_bet': 0.0,
        'hands': [], 'active_hand_idx': 0, 'dealer_hand': [], 'has_settled': False,
        'bankrupt_count': 0, 
        'counts': {k: 0 for k in [str(i) for i in range(2,10)] + ['10/J/Q/K', 'A']}
    }

# --- 3. 弹窗系统 ---
@st.dialog("🎰 欢迎来到拉斯维加斯精英俱乐部")
def welcome_gift_dialog():
    st.markdown("""
    <div style="text-align: center;">
        <h1 style="color: #00ffcc;">领航者，欢迎归队</h1>
        <p style="font-size: 1.1rem;">这是为您准备的<b>顶级算牌师启动计划</b>。</p>
        <div style="background: rgba(0, 255, 204, 0.1); padding: 30px; border-radius: 15px; border: 2px solid #00ffcc; margin: 20px 0;">
            <span style="font-size: 1.2rem; color: #8b949e;">初始运营资金</span><br>
            <span style="font-size: 3.5rem; color: #00ffcc; font-weight: bold;">$10,000</span>
        </div>
        <p style="color: #ffbb00; font-size: 0.9rem;">提示：1 Unit = $100。明智地管理你的筹码。</p>
    </div>
    """, unsafe_allow_html=True)
    if st.button("领取 10,000 启动资金并开始", use_container_width=True, type="primary"):
        st.session_state.sim_data['bankroll'] = 10000.0
        st.session_state.sim_data['history'] = [10000.0]
        st.session_state.first_visit = False
        play_coin_sound()
        st.rerun()

@st.dialog("🎰 维加斯紧急援助计划")
def claim_gift_dialog():
    sd = st.session_state.sim_data
    count = sd['bankrupt_count'] + 1
    prompts = [
        "看来你手气不佳，这是新人的首笔启动资金，祝你好运！",
        "又输光了？没关系，拉斯维加斯相信机会，拿去再战吧。",
        "这是第三次了。听着，筹码管理比算牌更重要，冷静一点。",
        "第四次... 赌场大亨不是一天练成的，但也别败得太快。",
        "第五次援助。我们甚至开始怀疑你是不是在故意输钱了。",
        "第六次。这是最后一次（我猜你上次也是这么想的）给你钱。",
        "第七次！你已经刷新了本俱乐部的救济记录，真的最后一次了！",
        "第八次援助。如果这是现实，你已经欠下一辈子债了。最后给一次！",
        "第九次。哪怕是赌场老板，耐心也快耗尽了。真的是绝笔金了！",
        "第十次！这是神圣的最终通牒。如果再输光，我就关掉这台模拟器！"
    ]
    current_prompt = prompts[min(count-1, 9)]
    st.markdown(f"### 第 {count} 次救济申请")
    st.write(f"**分析师警示：** {current_prompt}")
    st.markdown(f"""
    <div style="background: rgba(255, 187, 0, 0.1); padding: 20px; border-radius: 10px; border: 1px solid #ffbb00; text-align: center;">
        <h2 style="color: #ffbb00; margin: 0;">+ $5,000</h2>
        <p style="font-size: 0.8rem; color: #8b949e;">紧急备用金已就绪 (破产计数: {count})</p>
    </div>
    """, unsafe_allow_html=True)
    if st.button("我发誓这是最后一次，领取现金", use_container_width=True, type="primary"):
        sd['bankroll'] = 5000.0
        sd['history'].append(5000.0)
        sd['bankrupt_count'] += 1
        st.session_state.gift_claimed = True
        play_coin_sound()
        st.rerun()

# --- 4. 工具函数 ---
def calculate_score(hand):
    s, a = 0, 0
    for c in hand:
        if c == '10/J/Q/K': s += 10
        elif c == 'A': s += 11; a += 1
        else: s += int(c)
    while s > 21 and a > 0: s -= 10; a -= 1
    return s

def get_detailed_stats(p_hand, d_up_card, tc):
    ps = calculate_score(p_hand)
    
    # --- 修改部分：如果已经爆牌，胜率必须为 0 ---
    if ps > 21:
        return {"要牌胜率": 0, "停牌胜率": 0, "爆牌率": 100}
    # -------------------------------------------

    if not d_up_card: return {"要牌胜率": 50, "停牌胜率": 50, "爆牌率": 0}
    dv = 11 if d_up_card == 'A' else (10 if d_up_card == '10/J/Q/K' else int(d_up_card))
    hit_win = round(max(5, 45 + (tc * 1.5) - (ps-12)*6 if ps >=12 else 65))
    stand_win = round(max(5, 10 + (tc * 2.5) if dv >= 7 else 38 + (tc * 2)))
    bust_p = round(min(95, (ps - 10) * 8.2 if ps > 11 else 0))
    return {"要牌胜率": hit_win, "停牌胜率": stand_win, "爆牌率": bust_p}

def run_monte_carlo(p_hand, d_up, trials=500):
    wins = 0
    card_pool = [2,3,4,5,6,7,8,9,10,10,10,10,11]
    ps = calculate_score(p_hand)
    # --- 修改部分：蒙特卡洛同样需要先判断爆牌 ---
    if ps > 21: return 0.0
    # -------------------------------------------
    for _ in range(trials):
        temp_d = [11 if d_up == 'A' else (10 if d_up == '10/J/Q/K' else int(d_up))]
        while calculate_score(temp_d) < 17: temp_d.append(random.choice(card_pool))
        ds = calculate_score(temp_d)
        if ps <= 21:
            if ds > 21 or ps > ds: wins += 1
            elif ps == ds: wins += 0.5
    return round((wins / trials) * 100, 2)

def undo_card(data_obj, target_list):
    if target_list:
        val = str(target_list.pop())
        data_obj['cards_seen'] -= 1
        data_obj['counts'][val] -= 1
        if val in ['2','3','4','5','6']: data_obj['rc'] -= 1
        elif val in ['10/J/Q/K', 'A']: data_obj['rc'] += 1
        st.rerun()

def get_rank_info(balance):
    if balance >= 1000000: return "拉斯维加斯黑卡贵宾", "#000000", "#ffbb00"
    if balance >= 200000: return "拉斯维加斯金卡", "#FFD700", "#000000"
    if balance >= 75000: return "拉斯维加斯蓝卡", "#1E90FF", "#ffffff"
    if balance >= 30000: return "拉斯维加斯红卡", "#FF4500", "#ffffff"
    return "普通会员", "#30363d", "#c9d1d9"

# --- 5. 上帝视角 ---
def god_mode_page():
    m = st.session_state.mon_data
    st.title("🔭 战略分析指挥部")
    
    col_ctrl1, col_ctrl2 = st.columns([2, 1])
    with col_ctrl1:
        if st.button("🔥 开启下一局 (清空当前手牌，保留计数数据)", type="primary", use_container_width=True):
            m['dealer_hand'] = []
            for i in range(7): m['player_hands'][i] = []
            if 'last_mc' in st.session_state: del st.session_state.last_mc
            st.rerun()
    with col_ctrl2:
        if st.button("⬅️ 返回主菜单", use_container_width=True): st.session_state.page = "主页面"; st.rerun()

    with st.sidebar:
        m['decks'] = st.selectbox("牌组数量", [1,2,4,6,8], index=3)
        m['num_seats'] = st.slider("启用席位数量", 1, 7, m['num_seats'])
        m['my_seat'] = st.radio("监控我的席位", range(m['num_seats']), format_func=lambda x: f"席位 {x+1}")
        st.divider()
        st.write("**Hi-Lo 实时计数**")
        st.metric("流水数 (RC)", m['rc'])
        tc = m['rc'] / max(((m['decks'] * 52) - m['cards_seen']) / 52, 0.5)
        if tc >= 3:
            st.markdown(f'真数 (TC): <span class="high-tc">{tc:.2f}</span>', unsafe_allow_html=True)
            if 'played_sound' not in st.session_state or st.session_state.played_sound == False:
                play_coin_sound(); st.session_state.played_sound = True
        else:
            st.metric("真数 (TC)", f"{tc:.2f}")
            st.session_state.played_sound = False
        st.progress(min(max((tc + 5) / 10, 0.0), 1.0))
        
        if st.button("🔄 洗牌/完全重置"):
            m.update({'rc':0, 'cards_seen':0, 'dealer_hand':[], 'counts':{k:0 for k in m['counts']}})
            for i in range(7): m['player_hands'][i] = []
            st.rerun()

    tc = m['rc'] / max(((m['decks'] * 52) - m['cards_seen']) / 52, 0.5)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("真数 (TC)", f"{tc:.2f}")
    c2.metric("期望优势 (EV)", f"{(tc*0.5 - 0.5):.2f}%")
    c3.metric("已出牌", m['cards_seen'])
    c4.metric("建议下注量", f"{max(1, int(tc)) * 100} (Units: {max(1, int(tc))})" if tc > 1 else "100 (1 Unit)")
    
    my_h = m['player_hands'][m['my_seat']]
    d_up = m['dealer_hand'][0] if len(m['dealer_hand']) >= 1 else None
    
    if my_h and d_up:
        s = get_detailed_stats(my_h, d_up, tc)
        st.markdown("### 📊 实时概率洞察")
        v_col1, v_col2, v_col3 = st.columns(3)
        v_col1.write(f"🟢 要牌胜率: {s['要牌胜率']}%")
        v_col1.progress(s['要牌胜率']/100)
        v_col2.write(f"🛑 停牌胜率: {s['停牌胜率']}%")
        v_col2.progress(s['停牌胜率']/100)
        v_col3.write(f"💥 爆牌风险: {s['爆牌率']}%")
        v_col3.progress(s['爆牌率']/100)
        
        col_mc1, col_mc2 = st.columns([1, 2])
        if col_mc1.button("⚡ 发起蒙特卡洛暴力预测"):
            with st.spinner('🚀 正在分析牌堆数据...'):
                time.sleep(0.8)
                st.session_state.last_mc = run_monte_carlo(my_h, d_up)
        if 'last_mc' in st.session_state:
            st.markdown(f'''<div class="monte-carlo-box">🎯 深度模拟胜率: {st.session_state.last_mc}%</div>''', unsafe_allow_html=True)

    card_vals = [2, 3, 4, 5, 6, 7, 8, 9, '10/J/Q/K', 'A']
    st.markdown('<div class="dealer-zone">庄家录入区</div>', unsafe_allow_html=True)
    dc1, dc2 = st.columns([5, 1])
    dc1.write("".join([f'<div class="card-display">{c}</div>' for c in m['dealer_hand']]), unsafe_allow_html=True)
    if dc2.button("撤销", key="undo_d"): undo_card(m, m['dealer_hand'])
    d_row = st.columns(10)
    for i, v in enumerate(card_vals):
        if d_row[i].button(str(v), key=f"md_{v}"):
            m['cards_seen'] += 1; m['counts'][str(v)] += 1
            if v in [2,3,4,5,6]: m['rc'] += 1
            elif v in ['10/J/Q/K', 'A']: m['rc'] -= 1
            m['dealer_hand'].append(v); st.rerun()
    
    st.write("---")
    for s_idx in range(m['num_seats']):
        is_my = " (我的席位)" if s_idx == m['my_seat'] else ""
        st.markdown(f'<div class="player-zone">席位 {s_idx+1}{is_my}</div>', unsafe_allow_html=True)
        sc_1, sc_2 = st.columns([5, 1])
        sc_1.write("".join([f'<div class="card-display">{c}</div>' for c in m['player_hands'][s_idx]]), unsafe_allow_html=True)
        
        if sc_2.button("撤销", key=f"undo_s{s_idx}"): 
            undo_card(m, m['player_hands'][s_idx])
        
        p_row = st.columns(10)
        for i, v in enumerate(card_vals):
            if p_row[i].button(str(v), key=f"s{s_idx}_{v}"):
                m['cards_seen'] += 1; m['counts'][str(v)] += 1
                if v in [2,3,4,5,6]: m['rc'] += 1
                elif v in ['10/J/Q/K', 'A']: m['rc'] -= 1
                m['player_hands'][s_idx].append(v); st.rerun()

# --- 6. 模拟游戏页面 ---
def sim_mode_page():
    sd = st.session_state.sim_data
    total_cards = sd['decks'] * 52
    remaining_cards = total_cards - sd['cards_seen']
    tc = sd['rc'] / max((remaining_cards / 52), 0.5)
    
    st.title("🎮 实战模拟室")
    with st.sidebar:
        r_name, r_bg, r_c = get_rank_info(sd['bankroll'])
        st.markdown(f'<div class="rank-card" style="background:{r_bg}; color:{r_c};">当前段位: {r_name}</div>', unsafe_allow_html=True)
        st.metric("💰 账户余额", f"${sd['bankroll']:.2f}")
        
        if not sd['active'] and not sd['dealer_drawing'] and sd['cards_seen'] == 0:
            sd['decks'] = st.selectbox("选择牌组数量", [1, 2, 4, 6, 8], index=3)
        else:
            st.info(f"当前牌组: {sd['decks']} 副")
            
        st.metric("📊 真数 (TC)", f"{tc:.2f}")
        st.write(f"🎴 剩余牌数: **{remaining_cards}** / {total_cards}")
        st.progress(max(0.0, min(remaining_cards / total_cards, 1.0)))
        
        if st.button("🔄 手动重置/洗牌"):
            sd.update({'rc': 0, 'cards_seen': 0, 'counts': {k: 0 for k in sd['counts']}, 'active':False, 'dealer_drawing':False})
            st.rerun()
        if st.button("🛠️ 强制校准"):
            sd.update({'active': False, 'dealer_drawing': False, 'has_settled': False})
            st.rerun()
        if st.button("⬅️ 返回主菜单"): sd['active'] = False; st.session_state.page = "主页面"; st.rerun()
    
    def sim_draw_func():
        c = random.choice([2,3,4,5,6,7,8,9,'10/J/Q/K','A'])
        sd['cards_seen'] += 1; sd['counts'][str(c)] += 1
        if c in [2,3,4,5,6]: sd['rc'] += 1
        elif c in ['10/J/Q/K', 'A']: sd['rc'] -= 1
        return c

    if remaining_cards < 15 and not sd['active']:
        st.error("🚨 牌堆已耗尽！正在重新洗牌...")
        time.sleep(1.0)
        sd.update({'rc': 0, 'cards_seen': 0, 'counts': {k: 0 for k in sd['counts']}})
        st.rerun()

    if sd['bankroll'] < 100 and not sd['active'] and not sd['dealer_drawing']:
        st.warning("⚠️ 您的余额已不足 1 Unit ($100)，请返回主页面申请救济金！")
        st.session_state.gift_claimed = False 
    elif not sd['active'] and not sd['dealer_drawing']:
        st.markdown(f"""
        <div class="data-insight">
            📈 <b>数据实战参考:</b><br>
            流水 (RC): {sd['rc']} | 真数 (TC): {tc:.2f} | 预期优势 (EV): {(tc*0.5 - 0.5):.2f}%<br>
            建议下注量: <b>{max(1, int(tc)) if tc > 1 else 1} Units</b> (1 Unit = $100.0)
        </div>
        """, unsafe_allow_html=True)
        
        bet_val = st.number_input("押注额", 100.0, float(max(100.0, sd['bankroll'])), 100.0, step=100.0)
        if st.button("🎰 开始派牌", use_container_width=True):
            if sd['bankroll'] >= bet_val:
                sd['bankroll'] -= bet_val
                sd['dealer_hand'] = [sim_draw_func()]
                sd['hands'] = [{'cards': [sim_draw_func(), sim_draw_func()], 'bet': bet_val}]
                sd['active'] = True; sd['active_hand_idx'] = 0; sd['has_settled'] = False
                st.rerun()
    else:
        st.markdown('<div class="dealer-zone">庄家明牌</div>', unsafe_allow_html=True)
        d_display = "".join([f'<div class="card-display">{c}</div>' for c in sd['dealer_hand']])
        if sd['active']: d_display += '<div class="card-display" style="background:#30363d; border-color:#8b949e; color:#8b949e;">?</div>'
        st.write(d_display, unsafe_allow_html=True)
        
        for idx, h in enumerate(sd['hands']):
            active_style = "border: 2px solid #00ffcc;" if sd['active'] and idx == sd['active_hand_idx'] else ""
            st.markdown(f'<div class="player-zone" style="{active_style}">手牌 {idx+1} (${h["bet"]})</div>', unsafe_allow_html=True)
            st.write("".join([f'<div class="card-display">{c}</div>' for c in h['cards']]), unsafe_allow_html=True)

        if sd['active']:
            cur_h = sd['hands'][sd['active_hand_idx']]
            ps = calculate_score(cur_h['cards'])
            
            # --- UI 修改：如果爆牌显示更直观 ---
            if ps > 21:
                st.error("💥 已经爆牌！(超过21点)")
                stats = {"要牌胜率": 0, "停牌胜率": 0}
            else:
                stats = get_detailed_stats(cur_h['cards'], sd['dealer_hand'][0], tc)
                st.markdown(f"**💡 当前决策数据:** TC={tc:.2f} | 建议: {'停牌' if stats['停牌胜率'] > stats['要牌胜率'] else '要牌'}")
            # ----------------------------------
            
            c1, c2, c3, c4 = st.columns(4)
            if c1.button(f"要牌 ({stats['要牌胜率']}%)"):
                cur_h['cards'].append(sim_draw_func())
                if calculate_score(cur_h['cards']) > 21:
                    sd['active_hand_idx'] += 1
                    if sd['active_hand_idx'] >= len(sd['hands']): sd['active'] = False; sd['dealer_drawing'] = True
                st.rerun()
            if c2.button(f"停牌 ({stats['停牌胜率']}%)"):
                sd['active_hand_idx'] += 1
                if sd['active_hand_idx'] >= len(sd['hands']): sd['active'] = False; sd['dealer_drawing'] = True
                st.rerun()
            if c3.button("加倍", disabled=sd['bankroll'] < cur_h['bet'] or len(cur_h['cards']) > 2):
                sd['bankroll'] -= cur_h['bet']; cur_h['bet'] *= 2
                cur_h['cards'].append(sim_draw_func())
                sd['active_hand_idx'] += 1; sd['active'] = False; sd['dealer_drawing'] = True; st.rerun()
            if c4.button("分牌", disabled=not (len(cur_h['cards'])==2 and cur_h['cards'][0]==cur_h['cards'][1])):
                sd['bankroll'] -= cur_h['bet']
                c_split = cur_h['cards'].pop()
                sd['hands'].append({'cards': [c_split, sim_draw_func()], 'bet': cur_h['bet']})
                cur_h['cards'].append(sim_draw_func()); st.rerun()

        elif sd['dealer_drawing']:
            d_score = calculate_score(sd['dealer_hand'])
            if d_score < 17:
                if st.button("庄家补牌 ➡️", type="primary"):
                    sd['dealer_hand'].append(sim_draw_func()); st.rerun()
            else:
                if not sd['has_settled']:
                    total_win = 0
                    for h in sd['hands']:
                        ps = calculate_score(h['cards'])
                        if ps <= 21:
                            if d_score > 21 or ps > d_score: total_win += h['bet'] * 2
                            elif ps == d_score: total_win += h['bet']
                    sd['bankroll'] += total_win; sd['history'].append(sd['bankroll']); sd['has_settled'] = True; st.rerun()
                st.success(f"本局结束！庄家总分: {d_score}")
                if st.button("下一局", use_container_width=True):
                    sd.update({'active':False, 'dealer_drawing':False, 'dealer_hand':[], 'hands':[]})
                    st.rerun()

# --- 7. 路由逻辑 ---
if st.session_state.page == "主页面":
    if st.session_state.first_visit:
        welcome_gift_dialog()
    elif st.session_state.sim_data['bankroll'] < 100 and not st.session_state.gift_claimed:
        claim_gift_dialog()

    st.markdown("""
        <div style="text-align:center; padding: 50px 20px; background: linear-gradient(180deg, #0d1117 0%, #161b22 100%); border-bottom: 2px solid #00ffcc;">
            <h1 style="color: #00ffcc; text-shadow: 0 0 25px #00ffcc; font-size: 3rem; margin-bottom: 0;">BLACKJACK COMMANDER</h1>
            <p style="color: #8b949e; letter-spacing: 3px; font-weight: 300;">Vegas Elite Edition V19.0</p>
        </div>
    """, unsafe_allow_html=True)
    
    st.markdown('<marquee class="custom-marquee">系统状态: 启动资金 $10,000 已就绪... 1 Unit = $100... 真数 TC > 3 时开启金币声波警报...</marquee>', unsafe_allow_html=True)
    
    st.markdown("""
    <div class="tips-box">
        <b>💡 分析师建议:</b> 永远记住，RC（流水数）只是过程，TC（真数）才是你下注的唯一依据。当 TC < 1 时，庄家拥有统计学优势，此时应始终下注最低限额。
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔭 上帝视角 (实时战略分析)", use_container_width=True): st.session_state.page = "上帝视角"; st.rerun()
    with col2:
        if st.button("🎮 模拟游戏 (实战技巧训练)", use_container_width=True): st.session_state.page = "模拟游戏"; st.rerun()
    
    st.markdown('<div class="help-box">', unsafe_allow_html=True)
    st.subheader("📚 算牌师情报中心")
    h1, h2, h3 = st.columns(3)
    with h1:
        st.write("**Hi-Lo (高低法)**")
        st.caption("2-6为+1, 7-9为0, 10-A为-1。流水RC正值越高，玩家优势越大。")
    with h2:
        st.write("**真数 (TC)**")
        st.caption("TC = RC / 剩余牌组数。TC>=2 时开始增加注码。")
    with h3:
        st.write("**期望优势 (EV)**")
        st.caption("TC * 0.5% - 0.5%。衡量胜算的关键指标。")
    
    st.divider()
    st.subheader("🏆 拉斯维加斯荣耀体系 (Elite Edition)")
    st.markdown("""
    <div class="membership-list">
        <div>• <span class="rank-text" style="color:#FF4500; border:1px solid #FF4500;">红卡会员</span>: $30,000</div>
        <div>• <span class="rank-text" style="color:#1E90FF; border:1px solid #1E90FF;">蓝卡尊享</span>: $75,000</div>
        <div>• <span class="rank-text" style="color:#FFD700; border:1px solid #FFD700; text-shadow: 0 0 10px rgba(255,215,0,0.5);">黄金精英</span>: $200,000</div>
        <div>• <span class="rank-text" style="color:#ffbb00; background:#000; border:1px solid #ffbb00; padding: 4px 12px;">拉斯维加斯黑卡贵宾</span>: $1,000,000</div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

elif st.session_state.page == "上帝视角": god_mode_page()
elif st.session_state.page == "模拟游戏": sim_mode_page()
