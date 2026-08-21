"""
全国服务站时效查询系统
选择仓库+城市查询末端时效和快递时效
"""
import streamlit as st
import json
import os
import pandas as pd

# 页面配置
st.set_page_config(
    page_title='全国服务站时效查询',
    page_icon='🚚',
    layout='wide',
    initial_sidebar_state='expanded',
)

# 数据加载
DATA_PATH = os.path.join(os.path.dirname(__file__), '时效查询数据.json')

@st.cache_data
def load_data():
    with open(DATA_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)

data = load_data()
df = pd.DataFrame(data)

# ============================================================
# 自定义样式
# ============================================================
st.markdown("""
<style>
    .main-header {
        font-size: 2rem;
        font-weight: 700;
        color: #2C3441;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1rem;
        color: #666;
        margin-bottom: 2rem;
    }
    .result-card {
        background: #f8f9fa;
        padding: 1.5rem;
        border-radius: 12px;
        border-left: 4px solid #667eea;
        margin: 0.5rem 0;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        padding: 10px 20px;
        border-radius: 8px 8px 0 0;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================
# 侧边栏 - 筛选条件
# ============================================================
with st.sidebar:
    st.markdown('### 🔍 查询条件')
    
    # 仓库选择
    wh_order = ['总库', '廊坊库', '山东库', '沈阳库', '郑州库', '武汉库',
                '成都库', '咸阳库', '清远库', '贵州库', '新疆库']
    warehouses = ['全部'] + [w for w in wh_order if w in df['warehouse'].unique()]
    
    selected_wh = st.selectbox('选择仓库', warehouses)
    
    # 根据仓库筛选城市
    if selected_wh == '全部':
        cities = sorted(df['city'].unique().tolist())
    else:
        cities = sorted(df[df['warehouse'] == selected_wh]['city'].unique().tolist())
    
    cities_with_all = ['全部'] + cities
    selected_city = st.selectbox('选择城市', cities_with_all)
    
    st.divider()
    st.markdown('### 📊 数据概览')
    col1, col2 = st.columns(2)
    with col1:
        st.metric('库区数', df['warehouse'].nunique())
    with col2:
        st.metric('城市数', df['city'].nunique())
    col3, col4 = st.columns(2)
    with col3:
        st.metric('记录数', len(df))
    with col4:
        avg_terminal = df['terminal_time'].mean()
        st.metric('平均末端时效', f'{avg_terminal:.1f}天')

# ============================================================
# 主内容区
# ============================================================
st.markdown('<div class="main-header">🚚 全国服务站时效查询系统</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">选择仓库和城市，快速查询末端配送时效与快递时效</div>', unsafe_allow_html=True)

# 筛选数据
if selected_wh == '全部':
    filtered = df
else:
    filtered = df[df['warehouse'] == selected_wh]

if selected_city == '全部':
    result = filtered
else:
    result = filtered[filtered['city'] == selected_city]

# ============================================================
# Tab 页面
# ============================================================
tab1, tab2, tab3 = st.tabs(['🔎 时效查询', '📋 完整数据', '📈 时效分布'])

with tab1:
    st.markdown('### 查询结果')
    
    if selected_wh == '全部' and selected_city == '全部':
        st.info('👈 请在左侧选择仓库或城市进行查询')
        
        # 显示所有库区汇总
        summary = df.groupby('warehouse').agg({
            'city': 'count',
            'terminal_time': 'mean',
            'express_time': 'mean',
            'km_max': 'max'
        }).reset_index()
        summary.columns = ['库区', '城市数量', '平均末端时效(天)', '平均快递时效(天)', '最远公里数']
        summary = summary.sort_values('库区', key=lambda x: x.map(
            {w: i for i, w in enumerate(wh_order)}
        ))
        st.dataframe(summary, use_container_width=True, hide_index=True)
    else:
        # 显示查询结果卡片
        for _, row in result.iterrows():
            terminal_days = int(row['terminal_time']) if row['terminal_time'] == int(row['terminal_time']) else row['terminal_time']
            express_days = int(row['express_time']) if row['express_time'] == int(row['express_time']) else row['express_time']
            
            col1, col2, col3, col4 = st.columns([2, 2, 2, 2])
            with col1:
                st.markdown(f"""
                <div class="result-card">
                    <div style="color:#666;font-size:0.85rem;">库区</div>
                    <div style="font-size:1.2rem;font-weight:700;color:#2C3441;">{row['warehouse']}</div>
                </div>
                """, unsafe_allow_html=True)
            with col2:
                st.markdown(f"""
                <div class="result-card">
                    <div style="color:#666;font-size:0.85rem;">城市</div>
                    <div style="font-size:1.2rem;font-weight:700;color:#2C3441;">{row['province']} · {row['city']}</div>
                </div>
                """, unsafe_allow_html=True)
            with col3:
                color = '#27ae60' if terminal_days <= 1 else ('#f39c12' if terminal_days <= 2 else '#e74c3c')
                st.markdown(f"""
                <div class="result-card" style="border-left-color:{color};">
                    <div style="color:#666;font-size:0.85rem;">末端时效</div>
                    <div style="font-size:1.5rem;font-weight:700;color:{color};">{terminal_days}天</div>
                </div>
                """, unsafe_allow_html=True)
            with col4:
                color = '#27ae60' if express_days <= 1 else ('#f39c12' if express_days <= 2 else '#e74c3c')
                st.markdown(f"""
                <div class="result-card" style="border-left-color:{color};">
                    <div style="color:#666;font-size:0.85rem;">快递时效</div>
                    <div style="font-size:1.5rem;font-weight:700;color:{color};">{express_days}天</div>
                </div>
                """, unsafe_allow_html=True)
            
            st.markdown(f'<div style="color:#999;font-size:0.8rem;margin:-0.5rem 0 1rem 1.5rem;">末端配送公里数: {row["km_min"]}-{row["km_max"]} km | 服务站数量: {row["count"]}个</div>', unsafe_allow_html=True)

with tab2:
    st.markdown('### 完整数据表')
    
    # 搜索框
    search = st.text_input('🔍 搜索城市名称', placeholder='输入城市名搜索...')
    
    if search:
        display_df = result[result['city'].str.contains(search, na=False)]
    else:
        display_df = result
    
    display_df = display_df[['warehouse', 'province', 'city', 'count', 'km_min', 'km_max', 'terminal_time', 'express_time']].copy()
    display_df.columns = ['库区', '省', '城市', '服务站数', '最近公里', '最远公里', '末端时效(天)', '快递时效(天)']
    
    st.dataframe(display_df, use_container_width=True, hide_index=True, height=500)
    
    # 下载按钮
    csv = display_df.to_csv(index=False).encode('utf-8-sig')
    st.download_button(
        label='📥 下载当前查询结果 (CSV)',
        data=csv,
        file_name='时效查询结果.csv',
        mime='text/csv',
    )

with tab3:
    st.markdown('### 各库区时效汇总')
    
    # 库区时效汇总
    wh_summary = df.groupby('warehouse').agg({
        'city': 'count',
        'terminal_time': ['mean', 'max'],
        'express_time': ['mean', 'max'],
    }).reset_index()
    wh_summary.columns = ['库区', '城市数', '平均末端时效', '最大末端时效', '平均快递时效', '最大快递时效']
    
    wh_summary['排序'] = wh_summary['库区'].map({w: i for i, w in enumerate(wh_order)})
    wh_summary = wh_summary.sort_values('排序').drop('排序', axis=1)
    
    st.dataframe(wh_summary, use_container_width=True, hide_index=True)
    
    # 时效分布柱状图
    st.markdown('### 末端时效分布')
    terminal_dist = df['terminal_time'].value_counts().sort_index()
    st.bar_chart(terminal_dist, x_label='时效(天)', y_label='城市数量', color='#667eea')
    
    st.markdown('### 快递时效分布')
    express_dist = df['express_time'].value_counts().sort_index()
    st.bar_chart(express_dist, x_label='时效(天)', y_label='城市数量', color='#764ba2')

# 页脚
st.divider()
st.markdown('<div style="text-align:center;color:#999;font-size:0.8rem;">数据来源: 全国服务站公里数、时效、单价 | 更新时间: 2025.10.22</div>', unsafe_allow_html=True)
