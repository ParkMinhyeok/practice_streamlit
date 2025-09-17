import streamlit as st
import cv2
import numpy as np
import random

# 🖼️ 페이지 설정
st.set_page_config(layout="wide", page_title="추억 소환 퍼즐")
st.title("🧩 두근두근! 추억 소환 퍼즐")

# 📸 원본 이미지 로드 및 퍼즐 조각 생성
def create_puzzle_pieces(image_path, n):
    img = cv2.imread(image_path)
    if img is None:
        st.error(f"'{image_path}' 파일을 찾을 수 없습니다. 파일을 같은 폴더에 넣어주세요.")
        st.stop()
    
    # 이미지를 정사각형으로 자르고 크기 조절
    side = min(img.shape[0], img.shape[1])
    img = img[:side, :side]
    img = cv2.resize(img, (540, 540))
    
    piece_size = img.shape[0] // n
    pieces = []
    
    for i in range(n):
        for j in range(n):
            piece = img[i*piece_size:(i+1)*piece_size, j*j*piece_size:(j+1)*piece_size] # <--- 수정된 부분: j*j*piece_size -> j*piece_size
            piece = img[i*piece_size:(i+1)*piece_size, j*piece_size:(j+1)*piece_size]
            pieces.append(piece)
            
    return img, pieces

# 🕹️ 게임 상태 초기화 및 셔플
if "game_started" not in st.session_state:
    st.session_state.game_started = False
    st.session_state.difficulty_n = None

if not st.session_state.game_started:
    st.markdown("## 🕹️ 난이도를 선택하세요")
    st.markdown("---")
    
    # 난이도 선택 UI
    difficulty = st.radio(
        "퍼즐 크기를 선택하세요:",
        ('Easy (3x3)', 'Normal (5x5)', 'Hard (7x7)')
    )
    
    difficulty_mapping = {
        'Easy (3x3)': 3,
        'Normal (5x5)': 5,
        'Hard (7x7)': 7
    }
    
    st.session_state.difficulty_n = difficulty_mapping[difficulty]
    
    if st.button("게임 시작"):
        st.session_state.game_started = True
        st.rerun()

else:
    #  게임이 시작된 이후의 로직
    st.markdown("두 개의 퍼즐 조각을 클릭하여 위치를 바꾸고, 원래의 사진을 맞춰보세요!")
    
    if "shuffled_pieces" not in st.session_state:
        n = st.session_state.difficulty_n
        st.session_state.original_image, st.session_state.solved_pieces = create_puzzle_pieces("image_data/5.jpg", n)
        st.session_state.shuffled_pieces = st.session_state.solved_pieces.copy()
        random.shuffle(st.session_state.shuffled_pieces)
        st.session_state.moves = 0
        st.session_state.is_solved = False
        st.session_state.first_click_idx = None
    
    # 🎮 게임 로직 및 UI
    if st.session_state.is_solved:
        st.success(f"🎉 성공! {st.session_state.moves}번 만에 퍼즐을 완성했습니다!")
        st.image(cv2.cvtColor(st.session_state.original_image, cv2.COLOR_BGR2RGB), use_container_width=True, caption="추억의 사진")
        if st.button("다시 시작하기"):
            for key in st.session_state.keys():
                del st.session_state[key]
            st.rerun() 

    else:
        st.info(f"현재 이동 횟수: {st.session_state.moves}")

        n = int(np.sqrt(len(st.session_state.shuffled_pieces)))
        
        puzzle_container = st.container()
        
        with puzzle_container:
            for i in range(n):
                cols = st.columns(n)
                for j in range(n):
                    idx = i * n + j
                    piece = st.session_state.shuffled_pieces[idx]
                    
                    with cols[j]:
                        st.image(cv2.cvtColor(piece, cv2.COLOR_BGR2RGB), use_container_width=True,
                                 output_format="PNG", caption=f"조각 {idx+1}")
                        
                        button_label = "선택됨" if idx == st.session_state.first_click_idx else "선택"
                        
                        if st.button(button_label, key=f"select_{idx}"):
                            if st.session_state.first_click_idx is None:
                                st.session_state.first_click_idx = idx
                                st.rerun() 
                            elif st.session_state.first_click_idx == idx:
                                st.session_state.first_click_idx = None
                                st.rerun() 
                            else:
                                first_idx = st.session_state.first_click_idx
                                second_idx = idx
                                
                                st.session_state.shuffled_pieces[first_idx], st.session_state.shuffled_pieces[second_idx] = \
                                    st.session_state.shuffled_pieces[second_idx], st.session_state.shuffled_pieces[first_idx]
                                
                                st.session_state.moves += 1
                                
                                st.session_state.first_click_idx = None

                                is_solved = all(np.array_equal(st.session_state.shuffled_pieces[k], st.session_state.solved_pieces[k]) for k in range(len(st.session_state.solved_pieces)))
                                if is_solved:
                                    st.session_state.is_solved = True
                                
                                st.rerun()