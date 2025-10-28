import requests
from io import BytesIO
from PIL import Image
from colorthief import ColorThief
import numpy as np

def get_songs_image_name(item):
    """
    extract the album image URL and song name from a Spotify track item.
    """
    url = item['album']['images'][0]['url']
    name = item['name']
    return url, name

def get_list_songs_image_name(result):
    """
    list of [url, name] for each song.
    """
    songs = []
    for item in result.get('items', []):
        url, name = get_songs_image_name(item)
        # Ensure the URL is complete.
        if not url.startswith('http'):
            url = 'https:' + url
        songs.append([url, name])
    return songs

def get_dominant_color(url, resize_factor=0.5, quality=1):
    """
    downloads the image from the URL, resizes it using PIL,
    and then uses colorthief to get the dominant color.
    """
    try:
        response = requests.get(url)
        response.raise_for_status()
    except requests.RequestException:
        return (0, 0, 0)
    
    image = Image.open(BytesIO(response.content))
    
    new_width = max(1, int(image.width * resize_factor))
    new_height = max(1, int(image.height * resize_factor))
    resized_image = image.resize((new_width, new_height), Image.LANCZOS)
    
    image_io = BytesIO()
    resized_image.save(image_io, format='JPEG')
    image_io.seek(0)
    
    color_thief = ColorThief(image_io)
    dominant_color = color_thief.get_color(quality=quality)
    return dominant_color

def hex_to_rgb(hex_color):
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

def color_distance(color1, color2):
    return sum((c1 - c2) ** 2 for c1, c2 in zip(color1, color2)) ** 0.5

def get_top_n_songs_with_color(songs, target_color, n=100):
    songs_with_distance = []
    for song in songs:
        url, name = song
        dominant_color = get_dominant_color(url)
        distance = color_distance(dominant_color, target_color)
        songs_with_distance.append((song, distance))
    
    songs_with_distance.sort(key=lambda tup: tup[1])
    return [song for song, dist in songs_with_distance[:n]]