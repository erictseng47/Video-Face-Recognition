import os
import json
import boto3
import face_recognition
import numpy as np
import csv
import pickle
from PIL import Image

# === Initialize AWS Resources ===
s3 = boto3.client('s3')
dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('student_data')

# === Load known encodings from pickle file ===
with open('encoding', 'rb') as f:
    known_data = pickle.load(f)
    known_names = known_data['name']
    known_encodings = np.array(known_data['encoding'])

def recognize_face_from_frames(frame_dir):
    print("📸 Starting face recognition")
    for filename in os.listdir(frame_dir):
        if not filename.endswith(".jpeg"):
            continue

        image_path = os.path.join(frame_dir, filename)
        print(f"🔍 Analyzing image: {image_path}")
        image = face_recognition.load_image_file(image_path)

        face_locations = face_recognition.face_locations(image)
        face_encodings = face_recognition.face_encodings(image, face_locations)

        if len(face_encodings) == 0:
            print("⚠️ No faces detected")
            continue

        for face_encoding in face_encodings:
            matches = face_recognition.compare_faces(known_encodings, face_encoding)
            if True in matches:
                matched_index = matches.index(True)
                matched_name = known_names[matched_index]
                print(f"✅ Face recognized: {matched_name}")
                return matched_name

    print("🟥 No face matched.")
    return None

def face_recognition_handler(event, context):
    print("📥 Received event:", event)

    # === Parse bucket name and object key from the event ===
    record = event['Records'][0]
    bucket = record['s3']['bucket']['name']
    key = record['s3']['object']['key']

    download_path = f"/tmp/{os.path.basename(key)}"
    s3.download_file(bucket, key, download_path)
    print(f"✅ Video downloaded to {download_path}")

    # === Extract frames using ffmpeg ===
    frame_output_dir = "/tmp/"
    os.system(f"ffmpeg -i {download_path} -r 1 {frame_output_dir}image-%3d.jpeg")

    # === Perform face recognition ===
    matched_name = recognize_face_from_frames(frame_output_dir)

    if matched_name is None:
        print("🟥 No match found, skipping CSV upload.")
        return {
            'statusCode': 200,
            'body': json.dumps('No face matched')
        }

    # === Query DynamoDB for academic information ===
    print(f"🔍 Querying DynamoDB for student: {matched_name}")
    response = table.get_item(Key={'name': matched_name})

    if 'Item' not in response:
        print(f"❌ No academic record found for {matched_name}")
        academic_data = {"name": matched_name, "major": "unknown", "year": "unknown"}
    else:
        print(f"✅ Academic record found: {response['Item']}")
        academic_data = response['Item']

    # === Write result to CSV ===
    output_filename = os.path.splitext(os.path.basename(key))[0] + ".csv"
    output_path = f"/tmp/{output_filename}"
    with open(output_path, mode='w', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=["name", "major", "year"])
        writer.writeheader()
        writer.writerow(academic_data)
    print(f"✅ CSV file generated: {output_path}")

    # === Upload result to output bucket ===
    output_bucket = "cse546-project3-output-video"
    s3.upload_file(output_path, output_bucket, output_filename)
    print(f"📤 Uploaded to S3: {output_bucket}/{output_filename}")

    return {
        'statusCode': 200,
        'body': json.dumps(f"Processed and uploaded result for {matched_name}")
    }
