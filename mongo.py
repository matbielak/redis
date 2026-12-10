import pymongo
from pprint import pprint
from pymongo import MongoClient
from bson import ObjectId
from datetime import datetime
from pymongo.errors import ConnectionFailure, OperationFailure

MONGO_URI = "mongodb://localhost:27017"

client = MongoClient(MONGO_URI)
db = client["rest"]
collection = db["restauracje"]


def transaction(session):
    result = collection.update_one({"name":"ugabuga"},{"$set": {"name":"ugabuga new"}},session=session)

    if result.modified_count == 0:
        print("Restaurant not found!")

    result = collection.delete_one({"restaurant_id":"30075445"},{"$set": {"address.building":"-5"}},session=session)
                                   
                                   



while True:
    x = input("Decision:\t")

    match x:
        case "1":
            building = input("Building:")
            coord = input("Coord:").split(" ")
            street = input("Street:")
            zipcode = input("Zipcode:")
            borough = input("Borough:")
            cuisine = input("Cuisine:")
            name = input("Name:")   
            restaurant_id = input("Restaurant id:")

            print("Add grade? [1/0]")
            g = input("")
            grades = []
            while g == "1":
                date = input("Date (YYYY-MM-DD):")
                date = datetime.strptime(date,"%Y-%m-%d")
                grade = input("Grade:")
                score = input("Score:")
                grades.append({"date":date,"grade":grade,"score":score})
                print("Add grade? [1/0]")
                g = input("")
                

            new_doc = {"address": {"building": building,"coord": [coord[0], coord[1]],"street": street,"zipcode": zipcode},
                        "borough": borough,"cuisine": cuisine,"grades": grades,"name": name,"restaurant_id": restaurant_id}
            result = collection.insert_one(new_doc)
            print(result)

        case "2":
            cond = input("Enter condition (or ENTER for default):")
            if len(cond) == 0:
                cond = {"name":"ugabuga"}
            result = collection.find(cond)
            for r in result:
                pprint(r)
        case "3":
            cond = input("Enter condition (or ENTER for default):")
            if len(cond) == 0:
                cond = {"name":"ugabuga"}
            result = collection.delete_one(cond)
            pprint(result)
        case "4":
            cond = input("Enter condition (or ENTER for default):")
            if len(cond) == 0:
                cond = {"name":"ugabuga"}
            update = input("Enter update (or ENTER for default):")
            if len(update) == 0:
                update = {"$set": {"name":"ksjfs1"}}
            result = collection.update_one(cond,update)
            pprint(result)
        case "5":
            pass
            # try:
            #     with client.start_session() as session:
            #         session.with_transaction(transaction)
            #         print("Transaction committed successfully!")
        
            # except (ConnectionFailure, OperationFailure, ValueError) as e:
            #     print(f"Transaction failed and was rolled back: {e}")
            #     break
        case _:
            break
            