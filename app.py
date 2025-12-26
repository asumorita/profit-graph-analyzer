import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ページ設定
st.set_page_config(
    page_title="利益分析グラフツール",
    page_icon="📊",
    layout="wide"
)

# タイトル
st.title("📊 利益分析グラフツール")
st.write("CSVファイルをアップロードして、グラフで利益を分析しましょう！")

st.markdown("---")

# サンプルCSVのダウンロード
with st.expander("📥 サンプルCSVをダウンロード"):
    sample_data = pd.DataFrame({
        "商品名": ["ワイヤレスイヤホン", "スマホケース", "モバイルバッテリー", "USB充電器", "スマホスタンド", "ケーブル", "フィルム", "リング"],
        "仕入れ価格": [1000, 500, 1500, 800, 300, 200, 150, 100],
        "販売価格": [2500, 1200, 3500, 1800, 800, 500, 400, 300],
        "販売先": ["楽天市場", "Amazon", "Yahoo!ショッピング", "メルカリ", "楽天市場", "Amazon", "Yahoo!ショッピング", "メルカリ"]
    })
    
    csv_sample = sample_data.to_csv(index=False, encoding='utf-8-sig')
    st.download_button(
        label="📥 サンプルCSVをダウンロード",
        data=csv_sample,
        file_name="sample_products.csv",
        mime="text/csv"
    )

st.markdown("---")

# CSVアップロード
st.subheader("📤 CSVファイルをアップロード")

uploaded_file = st.file_uploader(
    "CSVファイルを選択してください",
    type=['csv'],
    help="商品名、仕入れ価格、販売価格、販売先の列を含むCSVファイル"
)

if uploaded_file is not None:
    try:
        # CSVを読み込み
        df = pd.read_csv(uploaded_file, encoding='utf-8-sig')
        
        # 列名のチェック
        required_columns = ["商品名", "仕入れ価格", "販売価格", "販売先"]
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            st.error(f"❌ 必要な列が見つかりません: {', '.join(missing_columns)}")
        else:
            # 手数料率の定義
            fee_rates = {
                "楽天市場": 10.0,
                "Amazon": 15.0,
                "Yahoo!ショッピング": 8.0,
                "メルカリ": 10.0
            }
            
            # 計算
            results = []
            for idx, row in df.iterrows():
                try:
                    product_name = row['商品名']
                    cost_price = float(row['仕入れ価格'])
                    selling_price = float(row['販売価格'])
                    platform = row['販売先']
                    
                    fee_rate = fee_rates.get(platform, 10.0)
                    fee = selling_price * (fee_rate / 100)
                    profit = selling_price - cost_price - fee
                    
                    if cost_price > 0:
                        profit_rate = (profit / cost_price) * 100
                    else:
                        profit_rate = 0
                    
                    results.append({
                        "商品名": product_name,
                        "仕入れ価格": int(cost_price),
                        "販売価格": int(selling_price),
                        "販売先": platform,
                        "手数料率": fee_rate,
                        "手数料": int(fee),
                        "利益": int(profit),
                        "利益率": round(profit_rate, 1)
                    })
                except:
                    continue
            
            if results:
                result_df = pd.DataFrame(results)
                
                # 統計情報
                total_products = len(result_df)
                total_cost = result_df['仕入れ価格'].sum()
                total_selling = result_df['販売価格'].sum()
                total_profit = result_df['利益'].sum()
                avg_profit_rate = result_df['利益率'].mean()
                
                st.markdown("---")
                st.subheader("📊 サマリー")
                
                col1, col2, col3, col4, col5 = st.columns(5)
                
                with col1:
                    st.metric("📦 商品数", f"{total_products}個")
                
                with col2:
                    st.metric("🛒 仕入れ合計", f"{total_cost:,}円")
                
                with col3:
                    st.metric("💴 販売合計", f"{total_selling:,}円")
                
                with col4:
                    if total_profit > 0:
                        st.metric("💰 利益合計", f"{total_profit:,}円", delta="黒字")
                    else:
                        st.metric("💸 損失合計", f"{abs(total_profit):,}円", delta="赤字", delta_color="inverse")
                
                with col5:
                    st.metric("📈 平均利益率", f"{avg_profit_rate:.1f}%")
                
                st.markdown("---")
                
                # タブで表示
                tab1, tab2, tab3 = st.tabs(["📊 グラフ分析", "📋 データ一覧", "🎯 利益商品のみ"])
                
                # タブ1：グラフ
                with tab1:
                    st.subheader("📊 グラフで見る利益分析")
                    
                    # グラフ1：商品ごとの利益（棒グラフ）
                    st.markdown("### 💰 商品ごとの利益")
                    
                    fig1 = px.bar(
                        result_df.sort_values('利益', ascending=True),
                        x='利益',
                        y='商品名',
                        orientation='h',
                        title='商品ごとの利益額',
                        labels={'利益': '利益（円）', '商品名': '商品名'},
                        color='利益',
                        color_continuous_scale=['red', 'yellow', 'green']
                    )
                    fig1.update_layout(height=400)
                    st.plotly_chart(fig1, use_container_width=True)
                    
                    st.markdown("---")
                    
                    # グラフ2：利益率（棒グラフ）
                    st.markdown("### 📈 商品ごとの利益率")
                    
                    fig2 = px.bar(
                        result_df.sort_values('利益率', ascending=True),
                        x='利益率',
                        y='商品名',
                        orientation='h',
                        title='商品ごとの利益率（%）',
                        labels={'利益率': '利益率（%）', '商品名': '商品名'},
                        color='利益率',
                        color_continuous_scale=['red', 'yellow', 'green']
                    )
                    fig2.update_layout(height=400)
                    st.plotly_chart(fig2, use_container_width=True)
                    
                    st.markdown("---")
                    
                    # グラフ3：販売先ごとの利益（円グラフ）
                    st.markdown("### 🏪 販売先ごとの利益")
                    
                    platform_profit = result_df.groupby('販売先')['利益'].sum().reset_index()
                    
                    fig3 = px.pie(
                        platform_profit,
                        values='利益',
                        names='販売先',
                        title='販売先ごとの利益配分',
                        hole=0.4
                    )
                    fig3.update_traces(textposition='inside', textinfo='percent+label')
                    st.plotly_chart(fig3, use_container_width=True)
                    
                    st.markdown("---")
                    
                    # グラフ4：販売先ごとの商品数（円グラフ）
                    st.markdown("### 📦 販売先ごとの商品数")
                    
                    platform_count = result_df['販売先'].value_counts().reset_index()
                    platform_count.columns = ['販売先', '商品数']
                    
                    fig4 = px.pie(
                        platform_count,
                        values='商品数',
                        names='販売先',
                        title='販売先ごとの商品配分',
                        hole=0.4
                    )
                    fig4.update_traces(textposition='inside', textinfo='percent+label')
                    st.plotly_chart(fig4, use_container_width=True)
                    
                    st.markdown("---")
                    
                    # グラフ5：仕入れ vs 販売（散布図）
                    st.markdown("### 💹 仕入れ価格 vs 販売価格")
                    
                    fig5 = px.scatter(
                        result_df,
                        x='仕入れ価格',
                        y='販売価格',
                        size='利益',
                        color='販売先',
                        hover_data=['商品名', '利益率'],
                        title='仕入れ価格と販売価格の関係（バブルの大きさ＝利益）',
                        labels={'仕入れ価格': '仕入れ価格（円）', '販売価格': '販売価格（円）'}
                    )
                    
                    # 対角線を追加（仕入れ＝販売の線）
                    max_price = max(result_df['販売価格'].max(), result_df['仕入れ価格'].max())
                    fig5.add_trace(go.Scatter(
                        x=[0, max_price],
                        y=[0, max_price],
                        mode='lines',
                        name='損益分岐点',
                        line=dict(color='red', dash='dash')
                    ))
                    
                    st.plotly_chart(fig5, use_container_width=True)
                
                # タブ2：データ一覧
                with tab2:
                    st.subheader("📋 全商品データ")
                    st.dataframe(result_df, use_container_width=True)
                    
                    # CSVダウンロード
                    csv_result = result_df.to_csv(index=False, encoding='utf-8-sig')
                    st.download_button(
                        label="📥 計算結果をCSVでダウンロード",
                        data=csv_result,
                        file_name="profit_analysis_result.csv",
                        mime="text/csv",
                        use_container_width=True
                    )
                
                # タブ3：利益商品のみ
                with tab3:
                    profit_items = result_df[result_df['利益'] > 0].sort_values('利益率', ascending=False)
                    
                    if len(profit_items) > 0:
                        st.success(f"✅ 利益が出る商品が {len(profit_items)} 個見つかりました！")
                        
                        # トップ3をハイライト
                        if len(profit_items) >= 3:
                            st.markdown("### 🏆 利益率トップ3")
                            
                            top3 = profit_items.head(3)
                            
                            col1, col2, col3 = st.columns(3)
                            
                            with col1:
                                st.markdown("#### 🥇 1位")
                                st.metric("商品名", top3.iloc[0]['商品名'])
                                st.metric("利益", f"{top3.iloc[0]['利益']:,}円")
                                st.metric("利益率", f"{top3.iloc[0]['利益率']}%")
                            
                            with col2:
                                st.markdown("#### 🥈 2位")
                                st.metric("商品名", top3.iloc[1]['商品名'])
                                st.metric("利益", f"{top3.iloc[1]['利益']:,}円")
                                st.metric("利益率", f"{top3.iloc[1]['利益率']}%")
                            
                            with col3:
                                st.markdown("#### 🥉 3位")
                                st.metric("商品名", top3.iloc[2]['商品名'])
                                st.metric("利益", f"{top3.iloc[2]['利益']:,}円")
                                st.metric("利益率", f"{top3.iloc[2]['利益率']}%")
                            
                            st.markdown("---")
                        
                        st.dataframe(profit_items, use_container_width=True)
                    else:
                        st.info("利益が出る商品はありませんでした。")
            else:
                st.error("❌ 計算できる商品がありませんでした。")
    
    except Exception as e:
        st.error(f"❌ ファイルの読み込みエラー: {str(e)}")

else:
    st.info("👆 CSVファイルをアップロードしてください。サンプルCSVで試すこともできます。")

# フッター
st.markdown("---")
st.caption("💡 ヒント: グラフを見ることで、どの商品が一番儲かるかが一目でわかります")
st.caption("Created with ❤️ by Streamlit")
