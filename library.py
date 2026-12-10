import redis
import sys
r = redis.Redis(
    host="localhost",
    port=6379,
    decode_responses=True,
)

   


try:
    r.ping()
    print("Redis działa")
except redis.exceptions.ConnectionError as e:
    print(f"Brak połączenia: {e}")
    sys.exit(1)

def get_next_book_id():
    r.set("bid",1,nx=True)
    bid = int(r.get("bid"))
    r.set("bid",bid+1)
    return str(bid)

def get_next_newspaper_id():
    r.set("nid",1,nx=True)
    nid = int(r.get("nid"))
    r.set("nid",nid+1)
    return str(nid)

def get_next_client_id():
    r.set("cid",1,nx=True)
    cid = int(r.get("cid"))
    r.set("nid",cid+1)
    return str(cid)

def add_item():
    ititle = input("tytul:")
    itype = input("ksiazka/gazeta:")
    iauthor = input("autor:")
    iyear = input("rok:")
    istatus = input("dost/wyp/uszk:")
    iid = "b"+get_next_book_id() if itype == "ksiazka" else "n"+get_next_newspaper_id()
    item_id = "item:"+iid
    if iid.startswith("b"):
        r.lpush("items:type:books",item_id)
    else:
        r.lpush("items:type:newspapers",item_id)
    if istatus.startswith("d"):
        r.lpush("items:available",item_id)
    r.hset(item_id, mapping={"title": ititle, "type": itype, "author": iauthor, "year": iyear, "status": istatus})
    r.lpush("items:all",item_id) 

def add_client():
    cfirst = input("Imie:")
    clast = input("Nazwisko:")
    cemail = input("Email:")
    cnumber = get_next_client_id()
    client_id = "client:c" + cnumber
    r.hset(client_id, mapping={"fist": cfirst, "last": clast, "email": cemail, "blocked":0})
    r.lpush("clients:all",client_id)

def get_members(items):
    pipe = r.pipeline()
    for item in items:
        pipe.hgetall(item)
    hashes = pipe.execute()
    result = dict(zip(items,hashes))
    for k,v in result.items():
        print(f"{k}:{v}")

while True:
    x = input(">").split(" ")
    match x[0]:
        case "set-limit":
            r.set("config:limit",x[1])
        case "get-limit":
            print(f"Limit wypozyczen: {r.get("config:limit")}")
        case "add-item":
            add_item()
        case "get-items":
            items = r.lrange("items:all",0,-1)
            get_members(items)
        case "get-available":
            get_members(r.lrange("items:available",0,-1))
        case "get-borrowed":
                get_members(r.lrange("items:borrowed",0,-1))
        case "get-books":
            get_members(r.lrange("items:type:books",0,-1))
        case "get-newspapers":
            get_members(r.lrange("items:type:newspapers",0,-1))
        case "get-item":
            print(r.hgetall(x[1]))
        case "remove-item":
            r.lrem("items:all",1,x[1])
            r.lrem("items:type:books",1,x[1])
            r.lrem("items:type:newspapers",1,x[1])
            r.lrem("items:available",1,x[1])
        case "add-client":
            add_client()
        case "get-clients":
            print(r.lrange("clients:all",0,-1))
        case "get-client":
            print(r.hgetall(x[1]))
        case "borrow-item":
            client, item = x[1],x[2]
            r.hset(item,mapping={"status":"wyp"})
            r.lrem("items:available",1,item)
            r.rpush("items:borrowed",item)
        case "return-item":
            client, item = x[1],x[2]
            r.hset(item,mapping={"status":"dos"})
            r.rpush("items:available",item)
            r.lrem("items:borrowed",1,item)


        case "exit":
            break
        case _:
            pass



# print(r.ping())  # True

# # Stringi
# r.set("imie", "Jan")
# print(r.get("imie"))  # Jan

# # Wygasanie klucza (TTL w sekundach)
# r.set("sesja:123", "dane", ex=60)
# print(r.ttl("sesja:123"))

# # Liczniki
# r.incr("odwiedziny")

# # Hash (jak słownik)
# r.hset("user:1", mapping={"name": "Anna", "age": 30})
# print(r.hgetall("user:1"))

# # Lista (np. kolejka)
# r.lpush("zadania", "a", "b")
# print(r.rpop("zadania"))