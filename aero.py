import cv2
import mediapipe as mp
import pygame
import time

# Initialize Pygame
pygame.init()

# Define screen width and height
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Hand Gesture Airplane Game")

# Define colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

# Define airplane parameters
AIRPLANE_WIDTH = 100  # Set the desired width
AIRPLANE_HEIGHT = 100  # Set the desired height
AIRPLANE_SPEED = 10  # Speed of the airplane

# Load airplane image (Make sure you have an 'airplane.png' image in the same directory)
try:
    airplane_img = pygame.image.load('airplane.png')
    airplane_img = pygame.transform.scale(airplane_img, (AIRPLANE_WIDTH, AIRPLANE_HEIGHT))
except Exception as e:
    print("Error loading airplane image:", e)

# Load cloud image for background (Make sure you have a 'cloud.png' image in the same directory)
try:
    cloud_img = pygame.image.load('cloud.png')
    cloud_img = pygame.transform.scale(cloud_img, (SCREEN_WIDTH, 150))  # Scale the cloud image to fit the screen width
except Exception as e:
    print("Error loading cloud image:", e)

# Initialize hand gesture recognition with MediaPipe
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(min_detection_confidence=0.7, min_tracking_confidence=0.5)

# Initialize webcam
cap = cv2.VideoCapture(0)

# Define initial position of the airplane
x_pos = SCREEN_WIDTH // 2
y_pos = SCREEN_HEIGHT - AIRPLANE_HEIGHT - 20

# Set the airplane speed to zero initially
x_velocity = 0
y_velocity = 0  # Vertical velocity for moving up and down

# Variables for cloud scrolling
cloud_x = 0
cloud_y = 0  # Initial vertical position of the cloud

# Game loop
running = True
while running:
    start_time = time.time()

    # Process the events (close the game if user presses the close button)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Capture frame from the webcam
    ret, frame = cap.read()

    if not ret:
        print("Error: Couldn't capture frame from the webcam.")
        break

    # Flip the frame horizontally to create a mirror image (for easier hand gesture control)
    frame = cv2.flip(frame, 1)

    # Convert the frame to RGB (MediaPipe expects RGB images)
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    # Process the frame with MediaPipe
    results = hands.process(frame_rgb)

    # Draw the hand landmarks if they are detected
    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            # Draw hand landmarks on the frame
            mp.solutions.drawing_utils.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            # Get the positions of the wrist and index finger
            wrist = hand_landmarks.landmark[mp_hands.HandLandmark.WRIST]
            index_finger = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]

            # Calculate the x position of the index finger and wrist
            wrist_x = int(wrist.x * SCREEN_WIDTH)
            index_x = int(index_finger.x * SCREEN_WIDTH)
            wrist_y = int(wrist.y * SCREEN_HEIGHT)
            index_y = int(index_finger.y * SCREEN_HEIGHT)

            # Determine the hand gesture direction (left or right)
            if index_x < wrist_x:
                x_velocity = -AIRPLANE_SPEED
            elif index_x > wrist_x:
                x_velocity = AIRPLANE_SPEED
            else:
                x_velocity = 0

            # Determine the vertical movement (up or down)
            if index_y < wrist_y:
                y_velocity = -AIRPLANE_SPEED
            elif index_y > wrist_y:
                y_velocity = AIRPLANE_SPEED
            else:
                y_velocity = 0

            # Check if the index finger is pointed up to move forward
            if index_y < wrist_y - 50:  # Adjust this threshold as needed
                y_velocity = 0  # Stop vertical movement
                x_velocity = AIRPLANE_SPEED  # Move forward

    # Update the airplane's position based on velocity
    x_pos += x_velocity
    y_pos += y_velocity

    # Prevent the airplane from going off-screen
    if x_pos < 0:
        x_pos = 0
    elif x_pos > SCREEN_WIDTH - AIRPLANE_WIDTH:
        x_pos = SCREEN_WIDTH - AIRPLANE_WIDTH

    if y_pos < 0:
        y_pos = 0
    elif y_pos > SCREEN_HEIGHT - AIRPLANE_HEIGHT:
        y_pos = SCREEN_HEIGHT - AIRPLANE_HEIGHT

    # Update the cloud position to create a scrolling effect
    cloud_y += 1  # Move the cloud down
    if cloud_y > SCREEN_HEIGHT:
        cloud_y = -150  # Reset cloud position to the top

    # Fill the screen with a black background
    screen.fill(BLACK)

    # Draw the cloud background (scrolling effect)
    screen.blit(cloud_img, (cloud_x, cloud_y))
    screen.blit(cloud_img, (cloud_x + SCREEN_WIDTH, cloud_y))  # Draw the second cloud image next to the first one

    # Draw the airplane on top of the clouds
    screen.blit(airplane_img, (x_pos, y_pos))

    # Update the display
    pygame.display.update()

    # Display the webcam feed in a separate window for debugging purposes
    cv2.imshow('Webcam Feed', frame)

    # Check if the 'q' key is pressed to quit the game
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

    # Frame rate control (to avoid high CPU usage)
    elapsed_time = time.time() - start_time
    if elapsed_time < 1/30:
        time.sleep(1/30 - elapsed_time)

# Release the camera and close the game window
cap.release()
cv2.destroyAllWindows()
pygame.quit()
