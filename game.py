import pygame

import requests

import vlc

import sys

import random





def load_highscore():

    try:

        with open("highscore.txt","r") as file:

            return int(file.read().strip())

    except Exception:

        # If the file doesn't exist yet or is corrupted, default score is 0

        return 0



def save_highscore(score):

    try:

        with open("highscore.txt", "w") as file:

            file.write(str(score))

    except Exception as e:

        print(f"there was an error saving score: {e}")

       

def fetch_quiz_data(search_query):



    # deezers public search url

    url =  "https://api.deezer.com/search"

    query_parameters = {"q": search_query}



    try:

        #send a request to deezer's servers

        response = requests.get(url, params=query_parameters )

        data = response.json()



        # Deezer returns its list of song tracks inside a list called "data"

        if "data" in data and len(data["data"]) > 0:

           #Return the full list of dictionaries back to the game

           return data["data"]

        else:

            print(f"No songs matched the search '{search_query} ")

            return []

       

    except Exception as e:

        print(f"Deezer API Error: Could not connect or parse data. Details: {e}")

        return []



def generate_round_data(track_list, current_genre_pool):

    if len(track_list) < 4:

        print("Error: We need at least 4 tracks to generate a quiz round!")

        return None

    # 1. Pick a random track from the list to be the correct answer

    correct_track = random.choice(track_list)

    correct_artist = correct_track.get('artist', {}).get('name')

    audio_preview_url = correct_track.get('preview')



    # 2. Pick wrong artists

    wrong_artists = []

    for artist in current_genre_pool:

        # Only add if it's not the correct artist for this round

        if artist.lower() != correct_artist.lower():

            wrong_artists.append(artist)



    #SAFETY CHECK

    while len(wrong_artists) < 3:

        wrong_artists.append("Unkown Artist")



    # 3. Take 3 random wrong artists and combine them with our 1 correct artist

    round_choices  = random.sample(wrong_artists, 3)

    round_choices.append(correct_artist)



    # 4. shuffle the answer pool

    random.shuffle(round_choices)



    # 5. PACK IT UP

    round_package = {

        "audio_url" : audio_preview_url,

        "correct_answer": correct_artist,

        "choices" : round_choices

    }

   

    return round_package



def load_new_round():

    global current_round, current_genre_pool

    # 2. Pick a random genre bucket to start with



    selected_choice = random.choice(list(my_genre_playlists.keys())) #eg "rap", "rock"

    current_genre_pool = my_genre_playlists[selected_choice]



    # 3. Pick who will be the correct artist for this round

    selected_artist = random.choice(current_genre_pool)



    # 4. Fetch the real track data for that artist and build the round package

    track_pool = fetch_quiz_data(selected_artist)

    current_round = generate_round_data(track_pool, current_genre_pool)



my_genre_playlists = {

    "rap": ["Baby Keem", "Drake", "Kendrick Lamar", "Tyler, The Creator", "Lil Tecca", "Playboi Carti", "Mac Miller", "Lil Yachty"],

    #"rock": ["Nirvana", "Radiohead", "Pink Floyd", "Linkin Park", "Green Day", "AC/DC", "Deep Purple"],

    "bedroom pop": ["Cuco", "Clairo", "Mac Demarco", "Steve Lacy", "PinkPantheress", "beabadoobee", "The Marías", "Frank Ocean", "Daniel Caesar" ]

}

3

#====================================AUDIO============================================#

# Create a global VLC player instance to handle background streaming

vlc_instance = vlc.Instance("--no-video") # --no-video ensures no blank windows pop up

audio_player = vlc_instance.media_player_new()



#====================================BOOT UP THE GAME============================================#

pygame.init()

screen = pygame.display.set_mode((1280,720))

clock = pygame.time.Clock()

#start with the main menu

running = True

game_state = "START_MENU"

#ARCADE ESQUE SCORE

current_score = 0

highscore = load_highscore()

load_new_round()



#=======================GRAPHICS==========================#

# DESIGN THEME & COLOR PALETTE (Dark Synth)

COLOR_BG       = (20, 18, 26)     # Deep midnight obsidian

COLOR_SURFACE  = (32, 28, 41)     # Sleek charcoal panel background

COLOR_ACCENT   = (157, 78, 221)   # Electric purple accents / titles

COLOR_TEXT     = (240, 237, 244)   # Crisp off-white for high readability

COLOR_MUTED    = (108, 117, 125)  # Soft gray for labels

COLOR_GREEN    = (56, 176, 0)     # Vibrant arcade green for buttons/scores

COLOR_BORDER   = (62, 53, 77)     # Subtle outline color for panels



#BUTTONS & INTERACTIVE AREAS

SCREEN_WIDTH = 1280

SCREEN_HEIGHT = 720



#Start button

start_rect = pygame.Rect(0, 0, 360, 90)

start_rect.center = (SCREEN_WIDTH // 2, 450)



# Next Button (Sleek action bar centered at the bottom)

next_rect = pygame.Rect(0, 0, 500, 80)

next_rect.center = (SCREEN_WIDTH // 2, 610)



# Balanced 2x2 Layout Matrix for Quiz Options

BUTTON_WIDTH  = 440

BUTTON_HEIGHT = 100

X_GAP         = 80   # Gap between left and right columns

Y_GAP         = 40   # Gap between top and bottom rows



left_column_x  = (SCREEN_WIDTH - (BUTTON_WIDTH * 2 + X_GAP)) // 2  

right_column_x = left_column_x + BUTTON_WIDTH + X_GAP

top_row_y      = 280

bottom_row_y   = top_row_y + BUTTON_HEIGHT + Y_GAP

game_buttons = [

    pygame.Rect(left_column_x,  top_row_y,    BUTTON_WIDTH, BUTTON_HEIGHT),  # Top Left

    pygame.Rect(right_column_x, top_row_y,    BUTTON_WIDTH, BUTTON_HEIGHT),  # Top Right

    pygame.Rect(left_column_x,  bottom_row_y, BUTTON_WIDTH, BUTTON_HEIGHT),  # Bottom Left

    pygame.Rect(right_column_x, bottom_row_y, BUTTON_WIDTH, BUTTON_HEIGHT)   # Bottom Right

]



#FONTS AND TEXT

font_huge  = pygame.font.Font(None, 110)  # For the dominant main question/title

font_main  = pygame.font.Font(None, 85)   # For the choice buttons and continue text

font_small = pygame.font.Font(None, 50)   # For the clean, compact HUD scores



start_text = font_main.render("Start", True, (255,255,255))

question_text = font_huge.render("Who is the Artist?", True, (255,255,0))

print()

while(running):

    #checks if user wants to quit

    for event in pygame.event.get():

        if event.type == pygame.QUIT:

            running = False



        #check when mouse clicks

        if event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:

                mouse_pos = pygame.mouse.get_pos()



                #check start menu clicks

                if game_state == "START_MENU":



                    if start_rect.collidepoint(mouse_pos):

                        game_state = "PLAYING"

                        current_score = 0

                        has_guessed = False



                        # 1. Check if we have a valid audio URL ready to go

                        if current_round and current_round["audio_url"]:

                            # 2. Convert the raw web link string into a VLC media target

                            media = vlc_instance.media_new(current_round["audio_url"])

                            audio_player.set_media(media)

                            audio_player.play()



                #check quiz game clicks

                elif game_state == "PLAYING":



                    if not has_guessed:

                        for i in range(len(game_buttons)):

                            if game_buttons[i].collidepoint(mouse_pos):

                                    has_guessed = True

                                    chosen_artist = current_round["choices"][i]

                                    correct_artist = current_round["correct_answer"]



                                    print(f"\nYou clicked Button {i+1}: '{chosen_artist}'")



                                        # 2. Check if the player guessed right!

                                    if chosen_artist == correct_artist:

                                        current_score += 1

                                        print(f"CORRECT! Score: {current_score}")

                                    else:

                                        print(f"GAME OVER! Final Score: {current_score}")



                                        if current_score > highscore:

                                            highscore = current_score

                                            save_highscore(highscore)

                                            print("NEW HIGHSCORE!")



                                        audio_player.stop()

                                        load_new_round()

                                        game_state = "START_MENU"

                                       

                    #NEXT ROUND NAVIGATION CLICK

                    else:

                        if next_rect.collidepoint(mouse_pos):

                            audio_player.stop()

                            load_new_round()

                            has_guessed = False



                            # Immediately stream the new round's audio

                            if current_round and current_round["audio_url"]:

                                media = vlc_instance.media_new(current_round["audio_url"])

                                audio_player.set_media(media)

                                audio_player.play()



    #start menu logic

    if game_state == "START_MENU":

        screen.fill(COLOR_BG)



        # MAIN MENU TITLE

        text_surface = font_huge.render("Guess The Artist!", True, COLOR_ACCENT)

        title_rect = text_surface.get_rect(center= (SCREEN_WIDTH//2 , 140))

        screen.blit(text_surface, title_rect)

       

        #HIGH SCORE SUBTITLE

        HS_surface = font_small.render(f"HIGH SCORE: {highscore}", True, COLOR_TEXT)

        HS_rect = HS_surface.get_rect(center=(640, 220))

        screen.blit(HS_surface, HS_rect)



        #PLAY BUTTON

        pygame.draw.rect(screen, COLOR_SURFACE, start_rect, border_radius= 15)

        pygame.draw.rect(screen, COLOR_ACCENT, start_rect, width=3, border_radius=15)#glowing border

        start_btn_text = font_main.render("PLAY", True, COLOR_TEXT)

        start_btn_rect = start_btn_text.get_rect(center=start_rect.center)

        screen.blit(start_btn_text, start_btn_rect)

       

    elif game_state == "PLAYING":

        screen.fill(COLOR_BG)

       

        #QUESTION TITLE

        question_surface = font_huge.render("Who Is The Artist?", True, COLOR_ACCENT)

        question_rect = question_surface.get_rect(center= (SCREEN_WIDTH//2 , 120))

        screen.blit(question_surface, question_rect)



        #SCORE INDICATOR

        score_surface = font_small.render(f"  STREAK: {current_score}", True, COLOR_MUTED)

        screen.blit(score_surface, (40, 30))

       

        #HIGHSCORE INDICATOR

        record_surface = font_small.render(f"HIGHSCORE: {highscore}", True, COLOR_MUTED) # Muted gray looks cleaner than loud white here

        record_rect = record_surface.get_rect(topright=(SCREEN_WIDTH - 40, 35))

        screen.blit(record_surface, record_rect)



        # Check if we have a valid round generated; if not, use a fallback list

        if current_round and "choices" in current_round:

            choices = current_round["choices"]

        else:

            choices = ["Loading...", "Loading...", "Loading...", "Loading..."]



        for i in range(len(game_buttons)):  

            button = game_buttons[i]



            # Draw the button and its border

            pygame.draw.rect(screen, COLOR_SURFACE, button, border_radius=12)

            pygame.draw.rect(screen, COLOR_ACCENT, button, width=2, border_radius=12)



            # Render the artist text at full size initially

            text_surface_choice = font_main.render(choices[i], True, COLOR_TEXT)

            text_rect = text_surface_choice.get_rect()

            max_allowed_width = button.width - 40



            # CRITICAL CAP: If the text is too wide, squish it to fit!

            if text_rect.width > max_allowed_width:

                text_surface_choice = pygame.transform.scale(text_surface_choice, (max_allowed_width, text_rect.height))

                text_rect = text_surface_choice.get_rect()



            # PERFECT ALIGNMENT: Force the text center to lock exactly to the button center

            text_rect.center = button.center

            screen.blit(text_surface_choice, text_rect)

       

        if has_guessed:

            pygame.draw.rect(screen, COLOR_GREEN, next_rect, border_radius= 12)

            next_text_surface = font_main.render("NEXT ROUND", True, COLOR_TEXT)

            next_text_rect = next_text_surface.get_rect(center=next_rect.center)

            screen.blit(next_text_surface, next_text_rect)



    pygame.display.flip()

    clock.tick(60)

pygame.quit()

sys.exit()