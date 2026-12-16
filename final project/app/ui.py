import os
import time
import pandas as pd
import requests
import streamlit as st
import plotly.express as px
from app.common import db

API=os.getenv('API_URL','http://api:8000')
st.set_page_config(page_title='Message screening',layout='wide')
st.title('Проверка входящих сообщений')
text=st.text_area('Текст сообщения',value='Congratulations, you won a free prize. Call now!')
if st.button('Проверить через очередь'):
    response=requests.post(API+'/enqueue',json={'text':text},timeout=10);response.raise_for_status()
    identifier=response.json()['request_id']
    for _ in range(50):
        response=requests.get(API+f'/results/{identifier}',timeout=10)
        if response.status_code==200:
            st.json(response.json());st.session_state['last_id']=identifier;break
        time.sleep(.2)
    else:st.info(f'Сообщение принято: {identifier}')
if 'last_id' in st.session_state:
    label=st.selectbox('Правильный класс',['Обычное сообщение','Спам'])
    if st.button('Сохранить разметку'):
        response=requests.post(API+f"/results/{st.session_state['last_id']}/label",json={'is_spam':int(label=='Спам')},timeout=10)
        response.raise_for_status();st.success('Разметка сохранена')
st.link_button('OpenAPI',os.getenv('PUBLIC_API_URL','http://localhost:8100')+'/docs')
with db() as con:
    versions=[r[0] for r in con.execute('SELECT DISTINCT model_version FROM predictions')]
    selected=st.multiselect('Версия модели',versions,default=versions)
    rows=con.execute('SELECT request_id,message,spam_probability,is_spam,model_version,source,true_label,created_at FROM predictions WHERE model_version=ANY(%s) ORDER BY created_at DESC LIMIT 1000',(selected,)).fetchall()
frame=pd.DataFrame(rows,columns=['request_id','message','spam_probability','is_spam','model_version','source','true_label','created_at'])
st.dataframe(frame)
if not frame.empty:
    st.plotly_chart(px.histogram(frame,x='spam_probability',color='model_version',nbins=20))
    st.plotly_chart(px.histogram(frame,x='created_at',color='is_spam'))
