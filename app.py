import streamlit as st
import pandas as pd
import os
from PIL import Image

# Configuração da Página
st.set_page_config(page_title="Gestor Escolar 230", layout="wide")

# --- BANCO DE DADOS SIMULADO ---
if 'alunos' not in st.session_state:
    # Criando 230 registros vazios para o exemplo
    st.session_state.alunos = pd.DataFrame({
        'ID': range(1, 231),
        'Nome': ['' for _ in range(230)],
        'Foto': [None for _ in range(230)],
        'Aula_Seg_Qua': ['Não Definido' for _ in range(230)],
        'Aula_Qui_Sab': ['Não Definido' for _ in range(230)]
    })

# --- CONFIGURAÇÃO DE HORÁRIOS ---
horarios_base = [
    "08:00 - 09:45", "10:00 - 11:45", "13:00 - 14:45", "15:00 - 16:45", "17:00 - 18:45"
]

slots_seg_qua = [f"{d} | {h}" for d in ["Segunda", "Terça", "Quarta"] for h in horarios_base]
slots_qui_sab = [f"{d} | {h}" for d in ["Quinta", "Sexta", "Sábado"] for h in horarios_base]

# --- FUNÇÕES DE CONTROLE ---
def verificar_vagas(escolha, coluna):
    if escolha == 'Não Definido': return True
    contagem = st.session_state.alunos[coluna].value_counts().get(escolha, 0)
    return contagem < 16

# --- INTERFACE ---
st.title("🏫 Sistema de Gestão de Turmas (230 Alunos)")
st.sidebar.header("Menu de Navegação")
menu = st.sidebar.radio("Ir para:", ["Dashboard de Vagas", "Cadastrar/Editar Aluno", "Lista de Chamada (Fotos)"])

# --- MÓDULO 1: DASHBOARD ---
if menu == "Dashboard de Vagas":
    st.subheader("Estado das Turmas (Limite: 16 alunos)")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.info("Bloco Segunda a Quarta")
        for s in slots_seg_qua:
            qtd = st.session_state.alunos['Aula_Seg_Qua'].value_counts().get(s, 0)
            st.write(f"{s}: **{qtd}/16**")
            st.progress(qtd / 16)

    with col2:
        st.info("Bloco Quinta a Sábado")
        for s in slots_qui_sab:
            qtd = st.session_state.alunos['Aula_Qui_Sab'].value_counts().get(s, 0)
            st.write(f"{s}: **{qtd}/16**")
            st.progress(qtd / 16)

# --- MÓDULO 2: CADASTRO E EDIÇÃO ---
elif menu == "Cadastrar/Editar Aluno":
    st.subheader("Editar Ficha do Aluno")
    id_aluno = st.number_input("Digite o ID do Aluno (1 a 230):", min_value=1, max_value=230)
    
    with st.expander(f"Editando Aluno ID #{id_aluno}", expanded=True):
        nome = st.text_input("Nome do Aluno", value=st.session_state.alunos.loc[id_aluno-1, 'Nome'])
        foto = st.file_uploader("Upload da Foto", type=['png', 'jpg', 'jpeg'])
        
        c1, c2 = st.columns(2)
        with c1:
            opcao_1 = st.selectbox("Aula 1 (Seg-Qua)", ['Não Definido'] + slots_seg_qua)
        with c2:
            opcao_2 = st.selectbox("Aula 2 (Qui-Sab)", ['Não Definido'] + slots_qui_sab)

        if st.button("Salvar Alterações"):
            # Validação de Vagas
            if verificar_vagas(opcao_1, 'Aula_Seg_Qua') and verificar_vagas(opcao_2, 'Aula_Qui_Sab'):
                st.session_state.alunos.at[id_aluno-1, 'Nome'] = nome
                st.session_state.alunos.at[id_aluno-1, 'Aula_Seg_Qua'] = opcao_1
                st.session_state.alunos.at[id_aluno-1, 'Aula_Qui_Sab'] = opcao_2
                if foto:
                    st.session_state.alunos.at[id_aluno-1, 'Foto'] = foto
                st.success(f"Dados do aluno {id_aluno} atualizados!")
            else:
                st.error("Erro: Um dos horários selecionados já atingiu o limite de 16 alunos!")

# --- MÓDULO 3: LISTA VISUAL ---
elif menu == "Lista de Chamada (Fotos)":
    filtro = st.selectbox("Filtrar por Turma:", ["Todos"] + slots_seg_qua + slots_qui_sab)
    
    dados_filtrados = st.session_state.alunos
    if filtro != "Todos":
        dados_filtrados = st.session_state.alunos[(st.session_state.alunos['Aula_Seg_Qua'] == filtro) | 
                                                  (st.session_state.alunos['Aula_Qui_Sab'] == filtro)]

    st.write(f"Exibindo {len(dados_filtrados[dados_filtrados['Nome'] != ''])} alunos matriculados nesta turma.")
    
    # Criar Grade de Fotos
    cols = st.columns(4)
    for idx, row in dados_filtrados.iterrows():
        if row['Nome'] != '':
            with cols[idx % 4]:
                if row['Foto'] is not None:
                    st.image(row['Foto'], width=150)
                else:
                    st.warning("Sem Foto")
                st.caption(f"**{row['Nome']}**")
                st.caption(f"ID: {row['ID']}")
