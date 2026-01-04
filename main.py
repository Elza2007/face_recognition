import cv2 as cv
import face_recognition as fr
import os
from PIL import Image

known_faces = []
known_names = []
known_files = []
db_loaded = False

def load_database(folder="database"):
    global db_loaded, known_faces, known_names
    if db_loaded:
        return

    #iterē caur datubāzi un katru vārdu tajā, saglabā katru seju kā 128-dimensionālu masīvu ar cilv. vārdu
    for persname in os.listdir(folder):
        for imgname in os.listdir(f"{folder}/{persname}"):
            photo = fr.load_image_file(f"{folder}/{persname}/{imgname}")
            encoded = fr.face_encodings(photo, known_face_locations=None, num_jitters=1)
            #[0]ieliek tikai masīvu, jo šbrīt endoced ir saraksts sarakstā kuros ir masīvs. cits veids kā ielikt?
            if len(encoded) > 0:
                known_faces.append(encoded[0])
                known_names.append(persname)
                known_files.append(imgname)

    print(f"Database loaded: {len(known_faces)} faces.")
    db_loaded = True

''' Priekš attēliem, bez web lapas
load_database()
test = cv.imread("joja1.jpeg")
test_rgb = cv.cvtColor(rec_frame, cv.COLOR_BGR2RGB)
small = cv.resize(test_rgb, (0,0), fx=0.25, fy=0.25)
#izveido 128-dimensionālu masīvu ar visu seju koordinātēm
face_coord = fr.face_locations(small, number_of_times_to_upsample=0, model='hog')
face_encod = fr.face_encodings(small, face_coord, num_jitters=1)
match = False
rect_coord = set()

for i, face_found in enumerate(face_encod):
    compare = fr.compare_faces(known_faces, face_found, tolerance = 0.6)
    similarity = fr.face_distance(known_faces, face_found)
    for j, is_match in enumerate(compare):
        if is_match:
            print(round(similarity[j], 3), " ", known_names[j], " ", known_files[j])
            rect_coord.add(face_coord[i] + (known_names[j],))
            match = True

if not match :
    print("No matches found")

print(rect_coord)

if len(rect_coord) > 0 :
    for top, right, bottom, left, name in rect_coord: 
        top *= 4; right *= 4; bottom *= 4; left *= 4
        rect_faces = cv.rectangle(rec_frame, (left, top), (right, bottom), (255, 0, 0), 1)
        rec_frame = cv.putText(rect_faces, name, (left, top), cv.FONT_HERSHEY_SIMPLEX, ((bottom-top)/70), (255, 0, 0), 2)
        photoShow = Image.fromarray(rec_frame)
        photoShow.save("rectangles.jpg")
'''
def recognize_faces(rec_frame):
    load_database()

    test_rgb = cv.cvtColor(rec_frame, cv.COLOR_BGR2RGB)
    small = cv.resize(test_rgb, (0,0), fx=0.5, fy=0.5)

    face_coord = fr.face_locations(small, model='hog')
    face_encod = fr.face_encodings(small, face_coord)

    rect_coord = []

    for i, face_found in enumerate(face_encod):
        compare = fr.compare_faces(known_faces, face_found, tolerance=0.60)
        dist = fr.face_distance(known_faces, face_found)

        for j, match in enumerate(compare):
            if match:
                top, right, bottom, left = face_coord[i]
                rect_coord.append((top, right, bottom, left, known_names[j]))

    output = rec_frame.copy()

    for top, right, bottom, left, name in rect_coord:
        top *= 2; right *= 2; bottom *= 2; left *= 2

        rect = cv.rectangle(output, (left, top), (right, bottom), (0, 0, 255), 2)
        rec_frame = cv.putText(rect, name, (left, top - 10), cv.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        if len(rect_coord) == 0:
            return rec_frame

    return rec_frame

#var saglabāt array kā jpg bildi mapē
#photoShow = Image.fromarray(test)
#photoShow.save("gray-image.jpg")
