"""
This module takes care of starting the API Server, Loading the DB and Adding the endpoints
"""
import os
from flask import Flask, request, jsonify, url_for
from flask_migrate import Migrate
from flask_swagger import swagger
from flask_cors import CORS
from utils import APIException, generate_sitemap
from admin import setup_admin
from models import db, User, UserProfile, Character, Planet, Favorite
# from models import Person

app = Flask(__name__)
app.url_map.strict_slashes = False

db_url = os.getenv("DATABASE_URL")
if db_url is not None:
    app.config['SQLALCHEMY_DATABASE_URI'] = db_url.replace(
        "postgres://", "postgresql://")
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:////tmp/test.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

MIGRATE = Migrate(app, db)
db.init_app(app)
CORS(app)
setup_admin(app)




# Handle/serialize errors like a JSON object


@app.errorhandler(APIException)
def handle_invalid_usage(error):
    return jsonify(error.to_dict()), error.status_code

# generate sitemap with all your endpoints


@app.route('/')
def sitemap():
    return generate_sitemap(app)


#GET CHARACTERS
#characters=people
@app.route('/people', methods=['GET'])
def get_characters():
    query=db.select(Character)
    all_characters = db.session.scalars(query).all()

    results = [char.serialize() for char in all_characters]
    return jsonify(results), 200


@app.route('/people/<int:people_id>', methods=['GET'])
def get_a_single_character(people_id):
    
    character=db.session.get(Character, people_id)
    if character is not None:
       return jsonify(character.serialize()), 200
    return jsonify({"msg":"This character has not been found"}), 404


#GET PLANETS
@app.route('/planets', methods=['GET'])
def get_planets():
    query = db.select(Planet)
    all_planets = db.session.scalars(query).all()
    results =[planet.serialize() for planet in all_planets]
    return jsonify(results), 200





@app.route('/planets/<int:planet_id>', methods=['GET'])
def get_a_single_planet(planet_id):
    planet=db.session.get(Planet, planet_id)
    if planet is not None:
        return jsonify(planet.serialize()), 200
    return jsonify({"msg":"This planet has not been found"}), 404


#GET USERS
@app.route('/users', methods=['GET'])
def get_users():
    query = db.select(User)
    all_users = db.session.scalars(query).all()
    results=[user.serialize() for user in all_users]
    return jsonify(results), 200


#GET FAVORITES
@app.route('/users/favorites/<int:user_id>', methods=['GET'])
def get_user_favorites(user_id):
   user_favorites = db.session.get(User, user_id)
   if user_favorites is None:
       return jsonify({"msg":"User's favorites not found"}), 404
   results = [fav.serialize() for fav in user_favorites.favorites]
   return jsonify(results), 200
  
   
#POST FAVORITES
@app.route('/favorite/planet/<int:planet_id>', methods=['POST'])
def add_favorite_planet(planet_id):
    user_id=1
    new_fav_planet = db.session.get(Planet, planet_id)
    if new_fav_planet is None:
        return jsonify({"msg": "Planet not found"}), 404
    
    query=db.select(Favorite).where(
        Favorite.user_id == user_id,
        Favorite.planet_id == planet_id
    )
    is_favorite=db.session.scalar(query)

    if is_favorite:
        return jsonify({"msg": f"{new_fav_planet.name} already in favorites"}), 400
    new_fav = Favorite(user_id=user_id, planet_id=planet_id)

    try:
        db.session.add(new_fav)
        db.session.commit()
        return jsonify({"msg": f"Planet {new_fav_planet.name} added to favorites"}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"msg": "Internet server error"}), 500



@app.route('/favorite/people/<int:people_id>', methods=['POST'])
def add_favorite_people(people_id):
    user_id=1
    new_fav_character = db.session.get(Character, people_id)
    if new_fav_character is None:
        return jsonify({"msg": "Character not found"}), 404
    
    query=db.select(Favorite).where(
        Favorite.user_id == user_id,
        Favorite.character_id == people_id
    )
    is_favorite=db.session.scalar(query)

    if is_favorite:
        return jsonify({"msg": f"{new_fav_character.name} already in favorites"}), 400
    new_fav = Favorite(user_id=user_id, character_id=people_id)

    try:
        db.session.add(new_fav)
        db.session.commit()
        return jsonify({"msg": f"{new_fav_character.name} added to favorites"}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"msg": "Internet server error"}), 500




#DELETE FAVORITES
@app.route('/favorite/planet/<int:planet_id>', methods=['DELETE'])
def erase_favorite_planet(planet_id):
    user_id = 1
    query = db.select(Favorite).where(
        Favorite.user_id == user_id,
        Favorite.planet_id == planet_id
    )

    favorite = db.session.scalar(query)
   
    if favorite is None:
        return jsonify({"msg": "Planet not found in favorites"}), 404
    try:
        db.session.delete(favorite)
        db.session.commit()
        return jsonify({"done": True, "msg": "Planet removed from favorites"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"msg": "Error deleting favorite"}), 500
       


@app.route('/favorite/people/<int:people_id>', methods=['DELETE'])
def erase_favorite_people(people_id):
    user_id = 1
    query = db.select(Favorite).where(
        Favorite.user_id == user_id,
        Favorite.character_id == people_id
    )

    favorite = db.session.scalar(query)
   
    if favorite is None:
        return jsonify({"msg": "Character not found in favorites"}), 404
    try:
        db.session.delete(favorite)
        db.session.commit()
        return jsonify({"done": True, "msg": "Character removed from favorites"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"msg": "Error deleting favorite"}), 500
       

    




# this only runs if `$ python src/app.py` is executed
if __name__ == '__main__':
    PORT = int(os.environ.get('PORT', 3000))
    app.run(host='0.0.0.0', port=PORT, debug=False)
