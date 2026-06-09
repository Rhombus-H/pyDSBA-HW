from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

import manager

app = FastAPI(title='Songs Dataset API')


class SongIn(BaseModel):
    title: str
    artists: list[str]


class SongOut(SongIn):
    id: int


@app.get('/songs', response_model=list[SongOut])
def list_songs():
    return manager.load_dataset()


@app.get('/songs/{song_id}', response_model=SongOut)
def read_song(song_id):
    song = manager.get_song(song_id)
    if song is None:
        raise HTTPException(status_code=404, detail='Песня не найдена')
    return song


@app.post('/songs', response_model=SongOut, status_code=201)
def create_song(song):
    if not song.title.strip() or not song.artists:
        raise HTTPException(status_code=400, detail='Нужны и название, и хотя бы один исполнитель')
    return manager.add_song(song.title.strip(), song.artists)


@app.delete('/songs/{song_id}')
def remove_song(song_id):
    if not manager.delete_song(song_id):
        raise HTTPException(status_code=404, detail='Песня не найдена')
    return {'deleted': song_id}
