# 使用輕量但可編譯的官方 Python 3.8 映像
FROM python:3.8-slim-buster

# 設定函數執行目錄
ARG FUNCTION_DIR="/home/app/"
WORKDIR ${FUNCTION_DIR}

# 安裝系統套件：ffmpeg、dlib 編譯所需的全部依賴
RUN apt-get update && \
    apt-get install -y \
        ffmpeg \
        cmake \
        g++ \
        build-essential \
        libboost-all-dev \
        libglib2.0-0 \
        libsm6 \
        libxext6 \
        libxrender-dev \
        git \
        curl && \
    apt-get clean

# 複製應用程式檔案
COPY handler.py .
COPY encoding .
COPY entry.sh .
COPY requirements.txt .

# 確保 entry.sh 可執行
RUN chmod +x entry.sh

# 安裝 Python 套件（dlib、face_recognition 會自動處理）
RUN pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# 安裝 AWS Lambda Runtime Interface Client
RUN pip install awslambdaric

# 加入 Lambda Emulator（二選一，可選擇安裝）
ADD https://github.com/aws/aws-lambda-runtime-interface-emulator/releases/latest/download/aws-lambda-rie /usr/bin/aws-lambda-rie
RUN chmod +x /usr/bin/aws-lambda-rie

# 設定 Lambda 容器啟動入口點
ENTRYPOINT ["/home/app/entry.sh"]
CMD ["handler.face_recognition_handler"]
