# Face Recognition with AWS Lambda
This project performs automatic face recognition from videos uploaded to Amazon S3, matches the face against pre-stored encodings, and queries a DynamoDB table for academic records. The final result is uploaded as a CSV to the output S3 bucket.

## 📦 Architecture
1. Input video is uploaded to S3
2. S3 triggers a Lambda function (Docker-based)
3. Lambda extracts frames using `ffmpeg`
4. Detect faces with `face_recognition`
5. Match against stored encodings
6. Retrieve info from DynamoDB
7. Upload CSV to output S3 bucket

## Technologies Used

- AWS Lambda (custom Docker container)
- Amazon S3 (input/output buckets)
- Amazon DynamoDB
- Python (ffmpeg, face_recognition, boto3)
- Docker, AWS CLI

## Project Structure
├── handler.py        # Main Lambda handler\
├── encoding          # Numpy serialized face encodings\
├── entry.sh          # Runs with Lambda emulator locally or in real Lambda\
├── student_data.json # Used to populate DynamoDB\
├── Dockerfile        # Custom image build config\
├── requirements.txt  # Specifies Python dependencies \
├── workload.py       # Test script (uploads videos to input S3)\
├── mapping           # Reference of result answer\
├── README.md         # Documentation


## AWS Resources
- AWS_ACCESS_KEY_ID :
  * `YOUR_AWS_ACCESS_KEY_ID`
- AWS_SECRET_ACCESS_KEY :
  * `YOUR_AWS_SECRET_ACCESS_KEY`
- S3 buckets:
  * imput bucket
    * `cse546-project3-input-video`
  * output bucket
    * `cse546-project3-output-video`
- ECR:
  * Repository name
    * `cse546-lambda-repo`
- Lambda:
  * Function name
    * `face-recognition-function`

## Execution Steps

### 1. Build Docker Image

```bash
docker build -t <Repository name> .
```

### 2. Tag and Push to ECR

```bash
# Tag image
docker tag face-recognition-lambda:latest <your-account-id>.dkr.ecr.<region>.amazonaws.com/face-recognition-lambda:latest

# Authenticate to ECR
aws ecr get-login-password --region <region> | \
docker login --username AWS --password-stdin <your-account-id>.dkr.ecr.<region>.amazonaws.com

# Push image
docker push <your-account-id>.dkr.ecr.<region>.amazonaws.com/face-recognition-lambda:latest
```

### 3. Create Lambda Function

### 4. Add S3 Trigger

### 5. Upload Video to Trigger Lambda


```bash
python3 workload.py 
```

## Output Example
Uploaded: test_36.mp4

Output CSV:
```
name,       major,            year
johnny_dep, computer_science, senior
```