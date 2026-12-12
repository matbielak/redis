import redis
import sys
import csv,datetime
r = redis.Redis(
    host="localhost",
    port=6379,
    decode_responses=True,
)


   
try:
    r.ping()
   # r.flushdb()
    
    print("Redis działa")
    r.set("config:limit",5)
except redis.exceptions.ConnectionError as e:
    print(f"Brak połączenia: {e}")
    sys.exit(1)

def test():
    januszid = "client:c"+get_next_client_id()
    mariolaid = "client:c"+get_next_client_id()
    r.hset(januszid, mapping={"first": "Janusz", "last": "Kowalski", "email": "j.kowalski@gmail.com", "blocked":0})
    r.hset(mariolaid, mapping={"first": "Mariola", "last": "Nowak", "email": "m.nowak@gmail.com", "blocked":0})
    r.sadd("clients:all",januszid,mariolaid)
    dygotid = "item:b"+get_next_book_id()
    politykaid = "item:n"+get_next_newspaper_id()
    neverlieid = "item:b"+get_next_book_id()
    r.hset(dygotid, mapping={"title": "Dygot", "type": "ksiazka", "author": "Jakub Malecki", "year": 2015, "status": "dost"})
    r.hset(neverlieid, mapping={"title": "Never Lie", "type": "ksiazka", "author": "Freida McFadden", "year": 2022, "status": "dost"})
    r.hset(politykaid, mapping={"title": "Polityka", "type": "gazeta", "author": "Wielu", "year": 2026, "status": "dost"})
    r.sadd("items:all",dygotid,politykaid,neverlieid)
    r.sadd("items:available",dygotid,politykaid,neverlieid)
    r.sadd("items:type:books",dygotid,neverlieid)
    r.sadd("items:type:newspapers",politykaid)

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
        r.sadd("items:type:books",item_id)
    else:
        r.sadd("items:type:newspapers",item_id)
    if istatus.startswith("d"):
        r.sadd("items:available",item_id)
    r.hset(item_id, mapping={"title": ititle, "type": itype, "author": iauthor, "year": iyear, "status": istatus})
    r.sadd("items:all",item_id) 
    log(f"add-item;{item_id}")

def add_client():
    cfirst = input("Imie:")
    clast = input("Nazwisko:")
    cemail = input("Email:")
    cnumber = get_next_client_id()
    client_id = "client:c" + cnumber
    r.hset(client_id, mapping={"first": cfirst, "last": clast, "email": cemail, "blocked":0})
    r.sadd("clients:all",client_id)
    log(f"add-client;{client_id}")

def get_members(items):
    pipe = r.pipeline()
    for item in items:
        pipe.hgetall(item)
    hashes = pipe.execute()
    result = dict(zip(items,hashes))
    for k,v in result.items():
        print(f"{k}:{v}")

def borrow_item(client,item):
    if r.sismember("items:available",item)==0:
        print(f"{item} wypozyczony/nie istnieje")
        return

    limit = int(r.get("config:limit"))
    
    borrowed = int(r.scard(client+":items"))
    if borrowed >= limit:
        print("Limit wypozyczen zostal osiagniety!")
        return
    
    r.hset(item,mapping={"status":"wyp"})
    r.sadd("client:"+client+":items",item)

    r.smove("items:available","items:borrowed",item)
    log(f"borrow-item;{client};{item}")

def return_item(client,item):
    if r.sismember("items:borrowed",item)==0:
        print(f"{item} nie jest wypozyczona!")
        return
    if r.sismember("client:"+client+":items",item)==0:
        print(f"{client} nie wypozyczyl {item}")
        return
    
    r.hset(item,mapping={"status":"dost"})
    r.srem("client:"+client+":items",item)
    
    r.smove("items:borrowed","items:available",item)
    log(f"return-item;{client};{item}")

def log(data):
    r.rpush("log:today",data)

# test()
while True:
    x = input(">").split(" ")
    match x[0]:
        case "set-limit":
            r.set("config:limit",x[1])
            log(f"set-limit;{x[1]}")
        case "get-limit":
            print(f"Limit wypozyczen: {r.get("config:limit")}")
        case "add-item":
            add_item()
        case "get-items":
            items = r.smembers("items:all")
            get_members(items)
        case "get-available":
            get_members(r.smembers("items:available"))
        case "get-borrowed":
                get_members(r.smembers("items:borrowed"))
        case "get-books":
            get_members(r.smembers("items:type:books"))
        case "get-newspapers":
            get_members(r.smembers("items:type:newspapers"))
        case "get-item":
            if len(x) < 2:
                print("<<<get-item item_id>>>")
                continue
            print(r.hgetall(x[1]))
        case "remove-item":
            if len(x) < 2:
                print("<remove-item item_id>>>")
                continue
            r.srem("items:all",x[1])
            r.srem("items:type:books",x[1])
            r.srem("items:type:newspapers",x[1])
            r.srem("items:available",x[1])
            log(f"remove-item;{x[1]}")
        case "add-client":
            add_client()
        case "get-clients":
            get_members(r.smembers("clients:all"))
        case "get-client":
            if len(x) < 2:
                print("<<<get-client client_id>>>")
                continue
            print(r.hgetall(x[1]))
        case "borrow-item":
            if len(x) < 3:
                print("<<<borrow-item client_id item_id>>>")
                continue
            client, item = x[1],x[2]
            borrow_item(client,item)
        case "return-item":
            if len(x) < 3:
                print("<<<return-item client_id item_id>>>")
                continue
            client, item = x[1],x[2]
            return_item(client,item)
        case "save-day":
            ops = r.lrange("log:today",0,-1)
            data = datetime.date.today().isoformat()
            with open(f"log_{data}.csv", "a", newline="", encoding="utf-8") as f:
                w = csv.writer(f, delimiter=";")
                for o in ops:
                    w.writerow(o.split(";"))
            r.delete("log:today")
        case "exit":
            break
        case "flush":
            r.flushdb()
        case "test":
            test()       
        case _:
            pass
