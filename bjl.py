import streamlit as st

# --- 1. 基础配置 ---
st.set_page_config(page_title="AI 实战回归版", layout="wide")

st.markdown("""
    <style>
    .stApp { background-color: #000; color: #fff; }
    div.stButton > button {
        width: 100% !important; height: 85px !important;
        font-size: 26px !important; font-weight: 900 !important;
        border-radius: 12px !important; margin-bottom: 10px !important;
    }
    div[data-testid="stVerticalBlock"] > div:nth-child(2) button { background: #1976D2 !important; }
    div[data-testid="stVerticalBlock"] > div:nth-child(3) button { background: #D32F2F !important; }
    div[data-testid="stVerticalBlock"] > div:nth-child(4) button { background: #388E3C !important; }
    
    .road-grid { 
        display: grid; grid-template-rows: repeat(6, 32px); grid-auto-flow: column; 
        gap: 3px; overflow-x: auto; background: #0a0a0a; padding: 12px; 
        border-radius: 10px; border: 1px solid #333; 
    }
    .dot { width: 30px; height: 30px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 13px; font-weight: bold; border: 1px solid rgba(255,255,255,0.1); }
    .empty-dot { border: 1px solid #222; }
    .P-dot { background: #1e88e5; color: white; } 
    .B-dot { background: #e53935; color: white; } 
    .T-dot { background: #4caf50; color: white; }
    
    .force-box {
        background: rgba(255, 69, 0, 0.12); 
        border: 1px solid #FF4500;
        border-left: 8px solid #FF4500; 
        padding: 15px; margin-top: 10px; border-radius: 8px;
    }
    </style>
""", unsafe_allow_html=True)

# --- 2. 数据初始化 ---
if 'history' not in st.session_state: st.session_state.history = []
if 'core_win' not in st.session_state: st.session_state.core_win = 0
if 'core_total' not in st.session_state: st.session_state.core_total = 0
if 'force_win' not in st.session_state: st.session_state.force_win = 0
if 'force_total' not in st.session_state: st.session_state.force_total = 0
if 'last_core_pred' not in st.session_state: st.session_state.last_core_pred = None
if 'last_force_pred' not in st.session_state: st.session_state.last_force_pred = None

# --- 3. 回归版算法引擎 ---
def get_pure(): return [x for x in st.session_state.history if x != 'T']

def analyze_all():
    pure = get_pure()
    hist = st.session_state.history
    
    msg, core_target, pattern, detail = "观察中", "NONE", "初始化", "录入 5 局开启核心 AI"
    force_target, force_reason = "NONE", ""

    # A. 核心 AI 逻辑 (回归强力版)
    if len(pure) >= 5:
        cols = []
        curr = [pure[0]]
        for i in range(1, len(pure)):
            if pure[i] == pure[i-1]: curr.append(pure[i])
            else: cols.append(curr); curr = [pure[i]]
        cols.append(curr)
        
        last_col = cols[-1]
        prev_col = cols[-2] if len(cols) > 1 else []
        
        # 1. 长龙：开 4 个直接跟
        if len(last_col) >= 4:
            core_target = last_col[0]
            msg, pattern, detail = f"【发现{core_target}龙】", "龙位连开", "长龙势头未断，建议直接顺龙"
        # 2. 单跳：连跳 3 手直接反
        elif len(cols) >= 3 and all(len(c)==1 for c in cols[-3:]):
            core_target = 'B' if last_col[0] == 'P' else 'P'
            msg, pattern, detail = "【单跳走势】", "1-1-1 模式", "大路跳位非常整齐，反手切入"
        # 3. 两室一厅：BB P -> P
        elif len(prev_col) == 2 and len(last_col) == 1:
            core_target = last_col[0]
            msg, pattern, detail = "【捕捉两室一厅】", "2-1 规律", "检测到经典拍拍连信号，看好连开"
        else:
            msg, core_target, pattern, detail = "规律寻找中", "NONE", "波段观望", "当前路纸较乱，等待经典规律"

    # B. 强制建议逻辑 (第 9 局开启，算法回归横向对比)
    if len(hist) >= 8: # 准备给第 9 局建议
        # 取上一列同一位置的对冲值
        prev_val = hist[-6] if hist[-6] != 'T' else (hist[-7] if len(hist)>7 else 'P')
        force_target = 'B' if prev_val == 'P' else 'P'
        force_reason = "珠盘路【横向跳位】对冲预测"
    else:
        force_target = "NONE"
        force_reason = "前 8 局数据采集中"
            
    return msg, core_target, pattern, detail, force_target, force_reason

def add_entry(val):
    if val != 'T':
        # 核心胜率统计
        if st.session_state.last_core_pred and st.session_state.last_core_pred != "NONE":
            if val == st.session_state.last_core_pred: st.session_state.core_win += 1
            st.session_state.core_total += 1
        # 盲跟胜率统计 (第 9 局起)
        elif len(st.session_state.history) >= 8:
            if st.session_state.last_force_pred and st.session_state.last_force_pred != "NONE":
                if val == st.session_state.last_force_pred: st.session_state.force_win += 1
                st.session_state.force_total += 1
    st.session_state.history.append(val)

# --- 4. 界面布局 ---
col_op, col_main = st.columns([1.6, 4])

with col_op:
    st.markdown("### 🎮 录入")
    if st.button("P (闲)"): add_entry('P')
    if st.button("B (庄)"): add_entry('B')
    if st.button("T (和)"): st.session_state.history.append('T')
    st.divider()
    if st.button("⬅️ 撤回"): 
        if st.session_state.history: st.session_state.history.pop()
    if st.button("🗑️ 重置"): 
        for k in ['history','core_win','core_total','force_win','force_total']: st.session_state[k] = ([] if k=='history' else 0)

with col_main:
    msg, c_target, patt, det, f_target, f_reason = analyze_all()
    st.session_state.last_core_pred = c_target
    st.session_state.last_force_pred = f_target
    
    with st.container(border=True):
        st.write(f"🏷️ {patt} | 盘数: {len(st.session_state.history)}")
        c_show = {"P": "买闲 PLAYER", "B": "买庄 BANKER", "NONE": "观望 WAIT"}[c_target]
        st.markdown(f"## {msg}")
        st.markdown(f"<h1 style='color:#FFD700; margin:0;'>【{c_show}】</h1>", unsafe_allow_html=True)
        st.caption(f"💡 思路: {det}")

        # 强制盲跟建议 (第 9 局开启)
        if len(st.session_state.history) >= 8 and c_target == "NONE":
            f_color = "#1e88e5" if f_target == 'P' else "#e53935"
            f_rate = (st.session_state.force_win/st.session_state.force_total*100) if st.session_state.force_total > 0 else 0
            st.markdown(f"""
                <div class="force-box">
                    <div style="display:flex; justify-content:space-between;">
                        <b style="color:#FF4500;">🆘 强制盲跟建议 (第9局已激活)</b>
                        <b style="color:#FF4500;">盲跟胜率: {f_rate:.1f}%</b>
                    </div>
                    <div style="font-size:28px; font-weight:900; color:{f_color}; margin:5px 0;">建议投: {f_target}</div>
                    <small style="color:#ccc;">逻辑: {f_reason} | 战绩: {st.session_state.force_win}/{st.session_state.force_total}</small>
                </div>
            """, unsafe_allow_html=True)
        elif len(st.session_state.history) < 8:
            st.info(f"等待数据累积... (当前 {len(st.session_state.history)}/8 局)")
        
        st.write("---")
        c1, c2, c3 = st.columns(3)
        with c1: st.metric("核心胜率", f"{(st.session_state.core_win/st.session_state.core_total*100 if st.session_state.core_total>0 else 0):.1f}%")
        with c2: st.metric("盲跟胜率", f"{(st.session_state.force_win/st.session_state.force_total*100 if st.session_state.force_total>0 else 0):.1f}%")
        with c3: 
            gap = 0
            if 'T' in st.session_state.history: gap = len(st.session_state.history) - 1 - (len(st.session_state.history) - 1 - st.session_state.history[::-1].index('T'))
            else: gap = len(st.session_state.history)
            st.metric("和局遗漏", f"{gap} 局")

    # --- 路单图渲染 ---
    st.write("### 📊 珠盘路")
    bead_html = '<div class="road-grid">'
    for i in range(max(72, ((len(st.session_state.history)//6)+1)*6)):
        if i < len(st.session_state.history):
            v = st.session_state.history[i]
            bead_html += f'<div class="dot {v}-dot">{v}</div>'
        else: bead_html += '<div class="dot empty-dot"></div>'
    st.markdown(bead_html + '</div>', unsafe_allow_html=True)

    st.write("### 📈 大路分析")
    pure_list = get_pure(); big_cols = []
    if pure_list:
        curr = [pure_list[0]]
        for i in range(1, len(pure_list)):
            if pure_list[i] == pure_list[i-1]: curr.append(pure_list[i])
            else: big_cols.append(curr); curr = [pure_list[i]]
        big_cols.append(curr)
    big_html = '<div class="road-grid">'
    for c in range(max(25, len(big_cols))):
        col_data = big_cols[c] if c < len(big_cols) else []
        for r in range(6):
            if r < len(col_data):
                v = col_data[r]; big_html += f'<div class="dot {v}-dot" style="width:24px; height:24px; font-size:10px;">{v}</div>'
            else: big_html += '<div class="dot empty-dot" style="width:24px; height:24px;"></div>'
    st.markdown(big_html + '</div>', unsafe_allow_html=True)