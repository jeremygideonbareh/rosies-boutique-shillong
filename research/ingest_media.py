import json
import os
import subprocess
import urllib.request
from pathlib import Path
from PIL import Image, ImageOps

PROJ = Path(r"c:\Users\cloud\OneDrive\Desktop\Hybrid_Second_Brain\clients website\rosies-boutique-shillong")
RAW_DIR = PROJ / "research" / "raw"
IMG_DIR = PROJ / "assets" / "img"
VID_DIR = PROJ / "assets" / "video"
RAW_DIR.mkdir(parents=True, exist_ok=True)
IMG_DIR.mkdir(parents=True, exist_ok=True)
VID_DIR.mkdir(parents=True, exist_ok=True)

PROFILE_URL = "https://scontent.cdninstagram.com/v/t51.2885-19/423450532_931169522045572_9212224628852744165_n.jpg?stp=dst-jpg_s150x150_tt6&_nc_cat=101&ig_cache_key=GKRXPRmEUpbM5E4DAOVf39F9Zdh-bkULAAAB1501500j-ccb7-5&ccb=7-5&_nc_sid=669407&efg=eyJ2ZW5jb2RlX3RhZyI6InByb2ZpbGVfcGljLnd3dy4xMDc5LkMzIn0%3D&_nc_ohc=YOWwE8oukfwQ7kNvwF10kLj&_nc_oc=Adq4lVUrVxYJ3wzmieGHA-S7bXgr14xSgjtEVYmE_yBy5KvNLElCFSvkZ6SJFvUMXsRcvkPLdyIzshdVGPVnMziC&_nc_zt=24&_nc_ht=scontent.cdninstagram.com&_nc_ss=78789&_nc_ct=RQosPBUCFQIAAAA&oh=00_AQVnE29iTPY-88GLiJDDYoWRdxmYsQVUplJdW_lJeEFCdw&oe=6B137265"

POSTS = [
    ("DgQRIwfz8N9", "Korean Cropped Blazer & Pleated Mini", "Tailored Sets", "Korean-style cropped blazer styled with a pleated mini skirt"),
    ("DgQTG6_z45O", "Fur-Trimmed Tailored Overcoat", "Outerwear", "Structured winter overcoat with soft fur lapel detail"),
    ("DgQSkFYzmXM", "Crimson Wool Capelet Shawl", "Outerwear", "Draped winter capelet shawl with plush collar trim"),
    ("DgLJPmByhxK", "Belted Atelier Coat Dress", "Dresses & Coats", "Longline belted coat dress styled in the Rynjah boutique"),
    ("DgNu-1FT3wf", "Pleated Tartan Mini Skirt", "Skirts & Knits", "Structured pleated mini skirt in classic winter weave"),
    ("DgQSDFizuJW", "Double-Breasted Bouclé Jacket", "Korean Tweed", "Tailored bouclé tweed jacket with brushed gold buttons"),
    ("DgQQXeczTJ1", "Cream Shearling Collar Jacket", "Outerwear", "Soft fleece-lined tailored jacket in winter neutral"),
    ("DgQPxhwz6n3", "Heritage Toggle Duffle Coat", "Outerwear", "Classic structured duffle overcoat with tailored lapels"),
    ("DgQO6K5zS6f", "Pearl-Button Cropped Cardigan", "Skirts & Knits", "Textured knit cardigan jacket for layered Shillong evenings"),
    ("DgQNu6PSb-V", "Collarless Tweed Atelier Blazer", "Korean Tweed", "Collarless tweed blazer with gold button trim"),
    ("DgQTqP5zdMv", "Plush Sherpa Zip Parka", "Winter Street", "Warm sherpa fleece jacket curated for Shillong winters"),
    ("DgNt59qz6YN", "Tailored Utility Overcoat", "Outerwear", "Longline winter jacket with structured shoulder"),
    ("DgLH_e-yVQM", "Winter Trench & Ankle Boots Edit", "Full Look", "Layered winter overcoat with turtleneck and leather ankle boots"),
    ("DgLGwyUSG7m", "Evening Lace & Tailored Blazer", "Evening Edit", "Delicate occasion dress paired with a sharp boutique blazer"),
    ("DgJoykeyZrY", "Quilted Down Parka Coat", "Winter Street", "Insulated winter parka with plush hood trim"),
    ("DgJoOGYy-M1", "Cropped Flight Fleece Jacket", "Winter Street", "Structured cropped flight jacket with warm fleece collar"),
    ("DgJl0poS4H5", "Aviator Shearling Jacket", "Winter Street", "Textured shearling flight jacket in warm neutral tones"),
    ("DgJk0AAy3zm", "Fur-Collar Winter Duffle", "Outerwear", "Plush fur-trimmed winter coat with quilted warmth"),
    ("DgJg1OqSgT1", "High-Collar Puffer Jacket", "Winter Street", "Clean-lined winter puffer jacket in boutique neutrals"),
    ("DgJgcCCylzO", "Rynjah Showroom Rack Drop", "New Arrivals", "Fresh winter outerwear rack curated at Rosie's Boutique"),
    ("DgJedEOSxiA", "Soft Fleece Zip Pullover", "Casualwear", "Cosy winter fleece layer in oatmeal and charcoal"),
    ("DgJb-Lcyh2Z", "Turtleneck, Skirt & Longline Coat", "Full Look", "Layered turtleneck knit with mini skirt and tailored overcoat"),
    ("DgJbAOVSAO1", "Structured Camel Wool Blazer", "Korean Tweed", "Tailored camel overcoat blazer for sharp daytime styling"),
    ("DgInb2My5jK", "Belted Plush Sherpa Wrap Coat", "Outerwear", "Belted plush winter wrap coat with oversized lapels"),
    ("DgIm61ySAbl", "Duffle Overcoat & Heeled Boots", "Footwear & Coats", "Winter duffle coat styled with boutique leather ankle boots"),
    ("DgIl9DcS68L", "Plush Collar Cropped Coat", "Outerwear", "Cropped winter parka jacket with statement collar"),
    ("DgIlfihyfcC", "Soft Faux-Fur Trim Cardigan", "Skirts & Knits", "Boutique winter cardigan trimmed with tonal faux fur"),
    ("DgIklMxypxj", "Cable-Knit Boutique Sweater", "Skirts & Knits", "Textured knit pullover curated for chilly hill mornings"),
    ("DgIjqtjyi64", "Brushed Wool Button Cardigan", "Skirts & Knits", "Warm brushed knit cardigan with subtle metallic buttons"),
    ("DgIjJv_yQJO", "Lounge Co-Ord & Soft Coat Set", "Casualwear", "Relaxed loungewear co-ord paired with a draped cardigan"),
    ("DgIipKqyLqf", "Jacquard Knit Outerwear Cardigan", "Skirts & Knits", "Patterned boutique knit cardigan with structured trim"),
    ("DgIhWP1SANs", "Showroom New-Arrival Knit Top", "Skirts & Knits", "Freshly steamed knit cardigan on boutique hanger"),
    ("Df8XfhvBanQ", "Winter Scarf & Parka Layering", "Accessories", "Coordinated winter coat paired with boutique scarf wrap"),
    ("DgQUxOFTdjY", "Men's Corduroy Fleece Joggers", "Menswear", "Warm corduroy fleece joggers in M–XL (₹1,500)"),
    ("DfpdpxMBaIF", "Slingbacks & Ankle Boots Shelf", "Footwear & Bags", "Boutique display of slingback heels and leather ankle boots"),
    ("DgLFasZScQU", "Boutique Drop Highlight", "New Arrivals", "Curated weekly new arrival from Rosie's Boutique Shillong"),
    ("DgJdHDsSc11", "Seasonal Edit Highlight", "New Arrivals", "Handpicked seasonal fashion piece from Rynjah showroom"),
    ("DgIh5T3y5Cp", "Atelier Styling Drop", "New Arrivals", "Limited-stock fashion arrival at Rosie's Boutique"),
]

URLS = {
    "DfpdpxMBaIF": "https://scontent.cdninstagram.com/v/t51.82787-15/899511566_29056418274015209_8605996006348906094_n.jpg?stp=dst-jpg_e35_s640x640_tt6&_nc_cat=111&ccb=7-5&_nc_sid=18de74&efg=eyJlZmdfdGFnIjoiQ0xJUFMuYmVzdF9pbWFnZV91cmxnZW4uQzMifQ%3D%3D&_nc_ohc=Av9P2js9hdUQ7kNvwEtNTPr&_nc_oc=AdqGPLnxsDEn6Tpy2xvMo9S800h8pXJPjWtAKINhVisT-DQy2O2i5FcLHKkdYN2qQpOIAeA2CY0EwX7G1rebI1ZJ&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&_nc_gid=SpkxZJbwsG9ANsLXljUPCw&_nc_ss=78789&_nc_ct=RQosPBUKFQwAAAA&oh=00_AQVND3SrN83Q-fsBYjy4P-sdFw7hTrY5hbXUJJXJS9brZg&oe=6B13725B",
    "DEPG5FnJgX8": "https://scontent.cdninstagram.com/v/t51.82787-15/859359434_17974751808161795_1192419658704023443_n.jpg?stp=dst-jpg_e35_s640x640_tt6&_nc_cat=100&ccb=7-5&_nc_sid=18de74&efg=eyJlZmdfdGFnIjoiQ0xJUFMuYmVzdF9pbWFnZV91cmxnZW4uQzMifQ%3D%3D&_nc_ohc=zRfabArHmQMQ7kNvwHxu-M5&_nc_oc=Ado6xjvNmPgUf8FczxyUYHgUW_ZhxaRpsMSOkNi8kya6hi45YCIoZFxtgNZoqs9Uto7v2ZjYO2X4559eKrd3ygfN&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&_nc_gid=SpkxZJbwsG9ANsLXljUPCw&_nc_ss=78789&_nc_ct=RQosPBUKFQQAAAA&oh=00_AQWiwk2VR3LUqN4F_yP0SpZt8bjL67a1O22Qac1SLO3rEA&oe=6B1388A7",
    "DgQUxOFTdjY": "https://scontent.cdninstagram.com/v/t51.82787-15/932492025_1481852277217955_1756353387536142266_n.jpg?stp=dst-jpg_e35_s640x640_tt6&_nc_cat=101&ccb=7-5&_nc_sid=18de74&efg=eyJlZmdfdGFnIjoiQ0xJUFMuYmVzdF9pbWFnZV91cmxnZW4uQzMifQ%3D%3D&_nc_ohc=Z32wuy7bVbgQ7kNvwG6eB97&_nc_oc=Adozaku5KEayUOz5332Q9CgqJGmnuUU3jAMZO_QHTWqcjWmlQO7zV6UmSbV-G4t1Mt3ccL-4E7blvW6uC16xC9hz&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&_nc_gid=SpkxZJbwsG9ANsLXljUPCw&_nc_ss=78789&_nc_ct=RQosPBUKFQwAAAA&oh=00_AQX4i7NKj9wqMJK359h7B3b6-uI1GYt_qjvvrSgH6Cf7Jg&oe=6B1382C9",
    "DgQTqP5zdMv": "https://scontent.cdninstagram.com/v/t51.82787-15/935933301_2292189904959221_8765308677407846499_n.jpg?stp=dst-jpg_e35_s640x640_tt6&_nc_cat=108&ccb=7-5&_nc_sid=18de74&efg=eyJlZmdfdGFnIjoiQ0xJUFMuYmVzdF9pbWFnZV91cmxnZW4uQzMifQ%3D%3D&_nc_ohc=mRk5De7PTgoQ7kNvwHJGAGK&_nc_oc=AdpsfdF-1YKOn6LoWIpx0HVxf5MCjpAE7UmA7dI0VbFO2LlDThuVzki870HrElXIGOVDCAlfH-FNFs5NgRBDRW7F&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&_nc_gid=SpkxZJbwsG9ANsLXljUPCw&_nc_ss=78789&_nc_ct=RQosPBUKFQwAAAA&oh=00_AQWr1rr6DECBoBRsD0BjXckhA6lqa1frhKSok_BJjo5xSg&oe=6B137FAE",
    "DgQTG6_z45O": "https://scontent.cdninstagram.com/v/t51.82787-15/936244750_1182918977745129_1254353585342507887_n.jpg?stp=dst-jpg_e35_s640x640_tt6&_nc_cat=107&ccb=7-5&_nc_sid=18de74&efg=eyJlZmdfdGFnIjoiQ0xJUFMuYmVzdF9pbWFnZV91cmxnZW4uQzMifQ%3D%3D&_nc_ohc=nE514vW-2EUQ7kNvwG8aaEC&_nc_oc=AdoLmpk0lrwfTCt_8W3TpXd5NvOkBhJ2nUcRT4qEFiJBF-XjPi3ZbNIyb2kbAyXNV4uz3WoMM0OAjMeXWdbXvRL9&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&_nc_gid=SpkxZJbwsG9ANsLXljUPCw&_nc_ss=78789&_nc_ct=RQosPBUKFQwAAAA&oh=00_AQWL0BxBJKonKgy4nHl9EoiFHrFXKEo5wPGkPFN3DJU2Eg&oe=6B13893A",
    "DgQSkFYzmXM": "https://scontent.cdninstagram.com/v/t51.82787-15/932632081_1905406623763143_4913126277187156260_n.jpg?stp=dst-jpg_e35_s640x640_tt6&_nc_cat=101&ccb=7-5&_nc_sid=18de74&efg=eyJlZmdfdGFnIjoiQ0xJUFMuYmVzdF9pbWFnZV91cmxnZW4uQzMifQ%3D%3D&_nc_ohc=tCAGIVGHttIQ7kNvwGizhy9&_nc_oc=AdqWSJqW5SA-acydpvINOWBLtr8hjn2w2K99cjHcOesWgY1IQttYo6JvyDaIbaenMmVB61hT9YyGtpjXb69NDB97&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&_nc_gid=SpkxZJbwsG9ANsLXljUPCw&_nc_ss=78789&_nc_ct=RQosPBUKFQwAAAA&oh=00_AQVnMFa3TgPRyDK23LI13vkgfE4igGuVJu7QR5Oa0nbBpA&oe=6B135E58",
    "DgQSDFizuJW": "https://scontent.cdninstagram.com/v/t51.82787-15/932263510_1951332982500352_7073575739165397694_n.jpg?stp=dst-jpg_e35_s640x640_tt6&_nc_cat=102&ccb=7-5&_nc_sid=18de74&efg=eyJlZmdfdGFnIjoiQ0xJUFMuYmVzdF9pbWFnZV91cmxnZW4uQzMifQ%3D%3D&_nc_ohc=99PgFL6yqsAQ7kNvwEIhO8I&_nc_oc=Adr8D4OMPvTuLGylW27ROsidcGnkAwZ5LHj2C3MW-EFjFMXCiIKm-wO9U9KJPPIY6iymGyAB-SVMIHezqB4-IG80&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&_nc_gid=SpkxZJbwsG9ANsLXljUPCw&_nc_ss=78789&_nc_ct=RQosPBUKFQwAAAA&oh=00_AQWVmMa6LRy3LzMhUWWAj5piBwwllzICY4pUUBvns4RC7g&oe=6B137570",
    "DgQRIwfz8N9": "https://scontent.cdninstagram.com/v/t51.82787-15/933406538_17979981849161795_6878695085279290682_n.jpg?stp=dst-jpg_e35_s640x640_tt6&_nc_cat=101&ccb=7-5&_nc_sid=18de74&efg=eyJlZmdfdGFnIjoiQ0xJUFMuYmVzdF9pbWFnZV91cmxnZW4uQzMifQ%3D%3D&_nc_ohc=H5YqEW3bbNEQ7kNvwG3CrKQ&_nc_oc=AdqoYHwP7hQQ02uqOl3MBfEo2t_KwZyr17Ulrsvmfgq6wTmV8eiFy5FeIKNjSInmPhTx_bdM_VbuCFN_SHVGXjf_&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&_nc_gid=SpkxZJbwsG9ANsLXljUPCw&_nc_ss=78789&_nc_ct=RQosPBUKFQwAAAA&oh=00_AQVqptGyK4Tf4PPhdo0lSuuh1onFCUTJhWcfad9tcBis0w&oe=6B137BCF",
    "DgQQXeczTJ1": "https://scontent.cdninstagram.com/v/t51.82787-15/934326731_2639029263229029_760051114851439243_n.jpg?stp=dst-jpg_e35_s640x640_tt6&_nc_cat=106&ccb=7-5&_nc_sid=18de74&efg=eyJlZmdfdGFnIjoiQ0xJUFMuYmVzdF9pbWFnZV91cmxnZW4uQzMifQ%3D%3D&_nc_ohc=bZ6kqC1CEaUQ7kNvwE2kpjc&_nc_oc=AdpxPWevBsdHFGXPjLgmce4Hoyf0OuPSbalQXaonr7px8gByP8-CXcfOmKXnC2nAZoxTQewDHEBFWuQxb7OrtVDi&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&_nc_gid=SpkxZJbwsG9ANsLXljUPCw&_nc_ss=78789&_nc_ct=RQosPBUKFQwAAAA&oh=00_AQV7Sk1Y579Zt_F6URrDcdWQnpA1cjafkxzmzkXb0tk72w&oe=6B136D7D",
    "DgQPxhwz6n3": "https://scontent.cdninstagram.com/v/t51.82787-15/933739728_2034867411222337_2076190655699828540_n.jpg?stp=dst-jpg_e35_s640x640_tt6&_nc_cat=103&ccb=7-5&_nc_sid=18de74&efg=eyJlZmdfdGFnIjoiQ0xJUFMuYmVzdF9pbWFnZV91cmxnZW4uQzMifQ%3D%3D&_nc_ohc=fHqLetPS0X4Q7kNvwGEm4aq&_nc_oc=AdrNqPRHAJa5snRYbWj6VF4qY193_ViyywxGwda4HC6o3SGnxswiXUGzrlI7HMBfSp957q-I2OiZ0_E71hs8wpf6&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&_nc_gid=SpkxZJbwsG9ANsLXljUPCw&_nc_ss=78789&_nc_ct=RQosPBUKFQwAAAA&oh=00_AQUfynLyPhOoi2lJ8Kipg7bNiR0qtdPB0YYwa6UVZuISvg&oe=6B137B49",
    "DgQO6K5zS6f": "https://scontent.cdninstagram.com/v/t51.82787-15/932986775_1857898062077911_3855970008004414657_n.jpg?stp=dst-jpg_e35_s640x640_tt6&_nc_cat=102&ccb=7-5&_nc_sid=18de74&efg=eyJlZmdfdGFnIjoiQ0xJUFMuYmVzdF9pbWFnZV91cmxnZW4uQzMifQ%3D%3D&_nc_ohc=1jpm0kiysC4Q7kNvwELxieq&_nc_oc=Adr0FYy8PSrCOixSuMgVIFNZSS2UOVi2bLgAngmttr1kRx0kmMH6A7QjomfOtnkJe_8mm1oDl6rW2M9NNevszxnv&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&_nc_gid=SpkxZJbwsG9ANsLXljUPCw&_nc_ss=78789&_nc_ct=RQosPBUKFQwAAAA&oh=00_AQWJBqxOmJPSt_HQQCRPoJaix6rRRdvEiJF5zTxZ_-a8eg&oe=6B13712A",
    "DgQNu6PSb-V": "https://scontent.cdninstagram.com/v/t51.82787-15/934221753_1853211462538704_4039499750999979170_n.jpg?stp=dst-jpg_e35_s640x640_tt6&_nc_cat=109&ccb=7-5&_nc_sid=18de74&efg=eyJlZmdfdGFnIjoiQ0xJUFMuYmVzdF9pbWFnZV91cmxnZW4uQzMifQ%3D%3D&_nc_ohc=4TCGG4wcl48Q7kNvwFnClQj&_nc_oc=Adoi5V7TgGOgHmwmdRNwXjuy0k2b0MAVKNJ79mcaWi99VTmUgq3QRJHx3Q-2CANTETFuMqeNt8a4sdXFVF_HW-0P&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&_nc_gid=SpkxZJbwsG9ANsLXljUPCw&_nc_ss=78789&_nc_ct=RQosPBUKFQwAAAA&oh=00_AQXqJkgzEONYpnlfxIrb71GCRvh5iGHJBdwXOSaxu7g9nw&oe=6B13604C",
    "DgNu-1FT3wf": "https://scontent.cdninstagram.com/v/t51.82787-15/932152258_1685986773110644_9151802490579408430_n.jpg?stp=dst-jpg_e35_s640x640_tt6&_nc_cat=101&ccb=7-5&_nc_sid=18de74&efg=eyJlZmdfdGFnIjoiQ0xJUFMuYmVzdF9pbWFnZV91cmxnZW4uQzMifQ%3D%3D&_nc_ohc=KiycJHrxfYsQ7kNvwGkpiqY&_nc_oc=AdopM06O_wNjeuM8vlYpGj3Oy9ZBTxo_1iiPgdjSf07EPDFQc08MoOG-23giPQnoMS2PbmxZuWov9ZjDyPMnZ_2-&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&_nc_gid=fmHZBHD4rHdFq73GOtgCPQ&_nc_ss=7b789&_nc_ct=RQosPBUKFQwAAAA&oh=00_AQWtIRtKN0iFNz1HD6RAxHi5yTmCUTzWqb9oZKoqI3g12w&oe=6B138858",
    "DgNt59qz6YN": "https://scontent.cdninstagram.com/v/t51.82787-15/931445887_1532600352262629_1779854322605687632_n.jpg?stp=dst-jpg_e35_s640x640_tt6&_nc_cat=100&ccb=7-5&_nc_sid=18de74&efg=eyJlZmdfdGFnIjoiQ0xJUFMuYmVzdF9pbWFnZV91cmxnZW4uQzMifQ%3D%3D&_nc_ohc=--0E5igQ56UQ7kNvwEmQINc&_nc_oc=AdrVthJuRNsnVDZT8w6VV5He_P8JXVfZh8cp8X0HLH54WjFHTUEKxPYVnfUioBVUB4i8XSkvgq3rBNd7hcLdk_a1&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&_nc_gid=fmHZBHD4rHdFq73GOtgCPQ&_nc_ss=7b789&_nc_ct=RQosPBUKFQwAAAA&oh=00_AQXNHSrVKvF79dAyKp9Jd-DlhuOafRiTd1Gnl2zKF3kroQ&oe=6B137E98",
    "DgLJPmByhxK": "https://scontent.cdninstagram.com/v/t51.82787-15/931012231_1852161546032357_8213815754380491617_n.jpg?stp=dst-jpg_e35_s640x640_tt6&_nc_cat=108&ccb=7-5&_nc_sid=18de74&efg=eyJlZmdfdGFnIjoiQ0xJUFMuYmVzdF9pbWFnZV91cmxnZW4uQzMifQ%3D%3D&_nc_ohc=EqibF4b_D0EQ7kNvwGdlrZX&_nc_oc=AdoPnm6RGwZuMXFzmYRqBC7G1Pymf4CkscmozvgGen2bqSTyt0QQuUmIBaHp9W1ZZP3GFps0M82do3M6-W9HU8s9&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&_nc_gid=fmHZBHD4rHdFq73GOtgCPQ&_nc_ss=7b789&_nc_ct=RQosPBUKFQwAAAA&oh=00_AQUsnv_KXQyFgfC1556NDCYtpnfRH-149dpWMOu8OxHpjQ&oe=6B138954",
    "DgLH_e-yVQM": "https://scontent.cdninstagram.com/v/t51.82787-15/924972725_2187679045165116_2187046877129771003_n.jpg?stp=dst-jpg_e35_s640x640_tt6&_nc_cat=105&ccb=7-5&_nc_sid=18de74&efg=eyJlZmdfdGFnIjoiQ0xJUFMuYmVzdF9pbWFnZV91cmxnZW4uQzMifQ%3D%3D&_nc_ohc=jQfTPvNpPh4Q7kNvwG3oCUo&_nc_oc=AdohHJZEQn7Z7WO0rXHvGvmzk0mp09Z3KxfaEYoiI05JDA2uYJWRPPN8hx_WaF7g7bRq9mikDYtaaa-4d2TAiX1f&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&_nc_gid=jNVOOAG5l0f-wL0Gz3HcjA&_nc_ss=7b789&_nc_ct=RQosPBUKFQwAAAA&oh=00_AQU6K4UKIc6TOjWjMJxkBIcuedFnBEa4T4sxjN_9HykHSg&oe=6B1366FB",
    "DgLGwyUSG7m": "https://scontent.cdninstagram.com/v/t51.82787-15/931796192_1158727406617509_2383451927367244215_n.jpg?stp=dst-jpg_e35_s640x640_tt6&_nc_cat=104&ccb=7-5&_nc_sid=18de74&efg=eyJlZmdfdGFnIjoiQ0xJUFMuYmVzdF9pbWFnZV91cmxnZW4uQzMifQ%3D%3D&_nc_ohc=jk2JylcmSYcQ7kNvwHLMagP&_nc_oc=AdpQJbDTp84VmnLO8nPdTv6fApTO26naJRKntInmi0-gwTGM9k09OyjfIYdSF8OHsPgG5t6lw7JVKaUyxNSst6ZC&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&_nc_gid=jNVOOAG5l0f-wL0Gz3HcjA&_nc_ss=7b789&_nc_ct=RQosPBUKFQwAAAA&oh=00_AQWyW2jcx28cmsCFwVa8lRFsdwhO1nnKtSN6nXqmOXVq2g&oe=6B138838",
    "DgLFasZScQU": "https://scontent.cdninstagram.com/v/t51.82787-15/929969814_1827262225093341_1932671037080376380_n.jpg?stp=dst-jpg_e35_s640x640_tt6&_nc_cat=101&ccb=7-5&_nc_sid=18de74&efg=eyJlZmdfdGFnIjoiQ0xJUFMuYmVzdF9pbWFnZV91cmxnZW4uQzMifQ%3D%3D&_nc_ohc=tYtJajCKB4UQ7kNvwGWNIeN&_nc_oc=AdpOCPBG-OlBgfbsWH8egcHaNqwwEq3aEjzcPmQ0BZu4vhvM2qqNo_XlLwOHJo1DhuE3zZVp9Bm8K914qlv3C-ML&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&_nc_gid=jNVOOAG5l0f-wL0Gz3HcjA&_nc_ss=7b789&_nc_ct=RQosPBUKFQwAAAA&oh=00_AQUeCQwdE6ca1lUA0nSKK6SeDyjfLpnmDawq8_hiS6NoQQ&oe=6B135542",
    "DgJoykeyZrY": "https://scontent.cdninstagram.com/v/t51.82787-15/931329890_1137553242330549_5983006872936093746_n.jpg?stp=dst-jpg_e35_s640x640_tt6&_nc_cat=103&ccb=7-5&_nc_sid=18de74&efg=eyJlZmdfdGFnIjoiQ0xJUFMuYmVzdF9pbWFnZV91cmxnZW4uQzMifQ%3D%3D&_nc_ohc=MQ12LqugXmUQ7kNvwGIeQ70&_nc_oc=AdpxLYFy4Odf5qW9F_hbGhYTmS6ARmiJq21xpwh4Pw6kae3ICMLqSIB9pHS0gkoWsBbA3_ngo0lcb4BXQMOwj7-r&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&_nc_gid=jNVOOAG5l0f-wL0Gz3HcjA&_nc_ss=7b789&_nc_ct=RQosPBUKFQwAAAA&oh=00_AQVHPmZl9isIdNnKlj-SkvTACgAWdQ6lPDziQ0tLFRjFbQ&oe=6B136906",
    "DgJoOGYy-M1": "https://scontent.cdninstagram.com/v/t51.82787-15/921523015_4198090700490814_3255683789790680345_n.jpg?stp=dst-jpg_e35_s640x640_tt6&_nc_cat=101&ccb=7-5&_nc_sid=18de74&efg=eyJlZmdfdGFnIjoiQ0xJUFMuYmVzdF9pbWFnZV91cmxnZW4uQzMifQ%3D%3D&_nc_ohc=dLVWiLOV2CEQ7kNvwF3NVZF&_nc_oc=Adq3Ayr2q89NXSyprZAqnIt65n3BHD5qScIInLu0kmjF565cQbHbFtmXCMbDCRQgLDyAf-wr7rA5iVqSQhicAfof&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&_nc_gid=jNVOOAG5l0f-wL0Gz3HcjA&_nc_ss=7b789&_nc_ct=RQosPBUKFQwAAAA&oh=00_AQWS8KafjlMPwRFi8gHNMuZuiKvPsVAhkCwah5KXL2mpzg&oe=6B136B6B",
    "DgJl0poS4H5": "https://scontent.cdninstagram.com/v/t51.82787-15/930674082_967102142900504_1655286491632279063_n.jpg?stp=dst-jpg_e35_s640x640_tt6&_nc_cat=109&ccb=7-5&_nc_sid=18de74&efg=eyJlZmdfdGFnIjoiQ0xJUFMuYmVzdF9pbWFnZV91cmxnZW4uQzMifQ%3D%3D&_nc_ohc=0PanDQ6SfgcQ7kNvwF3tcxW&_nc_oc=Adpf6en00RCzBCJabZ4WhqDjK4nMSp7R5I2yEfhEzFJ8P-8Q1LeQNrgdFSActdjLzDAjGC8tjbfTALXARxLmzZbO&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&_nc_gid=jNVOOAG5l0f-wL0Gz3HcjA&_nc_ss=7b789&_nc_ct=RQosPBUKFQwAAAA&oh=00_AQXYahX9t0rJMrMw-rJhXhf_eAEFfTEfYbM5Q41ZQdgfqg&oe=6B1378E0",
    "DgJk0AAy3zm": "https://scontent.cdninstagram.com/v/t51.82787-15/924129048_1514528197248491_9013795061865573545_n.jpg?stp=dst-jpg_e35_s640x640_tt6&_nc_cat=106&ccb=7-5&_nc_sid=18de74&efg=eyJlZmdfdGFnIjoiQ0xJUFMuYmVzdF9pbWFnZV91cmxnZW4uQzMifQ%3D%3D&_nc_ohc=x-KZOBSLY1MQ7kNvwE67xg2&_nc_oc=Adq7O9pkdGz6AuxnUblDQiWLBa013DnUzyuBxeTmyViub7ULhI4-Lv1zplsl9e7lT6VjXgwuwIh_rW220bbRcLH0&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&_nc_gid=jNVOOAG5l0f-wL0Gz3HcjA&_nc_ss=7b789&_nc_ct=RQosPBUKFQwAAAA&oh=00_AQVMabqvTT_5LZP5V58W7lpBEZGzyI6gME-7R4xDduwqTg&oe=6B1360FB",
    "DgJg1OqSgT1": "https://scontent.cdninstagram.com/v/t51.82787-15/921990798_1670356487822447_1443091823294172668_n.jpg?stp=dst-jpg_e35_s640x640_tt6&_nc_cat=102&ccb=7-5&_nc_sid=18de74&efg=eyJlZmdfdGFnIjoiQ0xJUFMuYmVzdF9pbWFnZV91cmxnZW4uQzMifQ%3D%3D&_nc_ohc=6BsgOBe7tVoQ7kNvwGmGvoO&_nc_oc=AdqRWgmXCPgbe3zrCkFPyem1wWDvvSs-9hxpfTIECObxURkIMrJlZHS-u2uTfUjYZfKyvsiV0alVphyfnuDGbe2W&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&_nc_gid=jNVOOAG5l0f-wL0Gz3HcjA&_nc_ss=7b789&_nc_ct=RQosPBUKFQwAAAA&oh=00_AQV8P6S6maaGG9BmpB6ewo8IN23CJYF6NBMpupjrRKyLZw&oe=6B1368AA",
    "DgJgcCCylzO": "https://scontent.cdninstagram.com/v/t51.82787-15/927730011_1455340146762915_4801447108535266160_n.jpg?stp=dst-jpg_e35_s640x640_tt6&_nc_cat=100&ccb=7-5&_nc_sid=18de74&efg=eyJlZmdfdGFnIjoiQ0xJUFMuYmVzdF9pbWFnZV91cmxnZW4uQzMifQ%3D%3D&_nc_ohc=uEpYsNbej1sQ7kNvwEKjPjM&_nc_oc=AdqhFuTDj5T2E5_LlC6qu9iMtyt531sbnb7Fu6iBONQf7mA8afWt9rqF3IPjOehHmUsR5wCU6OG4iXq1sUpr0NWn&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&_nc_gid=jNVOOAG5l0f-wL0Gz3HcjA&_nc_ss=7b789&_nc_ct=RQosPBUKFQwAAAA&oh=00_AQU9De2SNm7f9Ma25C-K0xBgX0AOOmIxu7VIOlUsSUl8BQ&oe=6B1355D2",
    "DgJedEOSxiA": "https://scontent.cdninstagram.com/v/t51.82787-15/928552852_1643100477012643_2676541891638963043_n.jpg?stp=dst-jpg_e35_s640x640_tt6&_nc_cat=105&ccb=7-5&_nc_sid=18de74&efg=eyJlZmdfdGFnIjoiQ0xJUFMuYmVzdF9pbWFnZV91cmxnZW4uQzMifQ%3D%3D&_nc_ohc=TPqVu9hsBeAQ7kNvwFt1cQt&_nc_oc=AdpvhhOb4J4lNT6FwEWtdORDc7c-F5YUnr4Kjq9rOpA7j844l4ihY8xJN9c7jUrDIO07ZxVi9B-B3vMi3o6qZ2aQ&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&_nc_gid=jNVOOAG5l0f-wL0Gz3HcjA&_nc_ss=7b789&_nc_ct=RQosPBUKFQwAAAA&oh=00_AQXnf5gARpJZh0KWJXt-tcuINmU2o7cFryiTWX8_pi1iUA&oe=6B136153",
    "DgJdHDsSc11": "https://scontent.cdninstagram.com/v/t51.82787-15/926522378_1850233029492832_501725295855776120_n.jpg?stp=dst-jpg_e35_s640x640_tt6&_nc_cat=105&ccb=7-5&_nc_sid=18de74&efg=eyJlZmdfdGFnIjoiQ0xJUFMuYmVzdF9pbWFnZV91cmxnZW4uQzMifQ%3D%3D&_nc_ohc=wmok1IAALy0Q7kNvwHTOUgU&_nc_oc=Adpp_uVb39tFCS6ePfr-jatLgyNBKg5fFxHKM-NdgVBVavaOK2RCAdOVJ96JlMR-LuASHzi5dGOp4JvcrigK-UUl&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&_nc_gid=jNVOOAG5l0f-wL0Gz3HcjA&_nc_ss=7b789&_nc_ct=RQosPBUKFQwAAAA&oh=00_AQUrfDn7XjuTAY2P2fs1jTsD53yIPtqA459TCElz5nS8Sg&oe=6B13627F",
    "DgJb-Lcyh2Z": "https://scontent.cdninstagram.com/v/t51.82787-15/927730006_1449794683989633_3518874501945426165_n.jpg?stp=dst-jpg_e35_s640x640_tt6&_nc_cat=110&ccb=7-5&_nc_sid=18de74&efg=eyJlZmdfdGFnIjoiQ0xJUFMuYmVzdF9pbWFnZV91cmxnZW4uQzMifQ%3D%3D&_nc_ohc=Ug5LWKLhjS0Q7kNvwFL8xMY&_nc_oc=AdpLhnXAvHPfqgRLcOibsd3A0ktI_EZ5C-G4t4xmnS8eGRaMjh7yD4EkVQSU5lg-GFaKPPD7HqLY9HWRQFT76EVD&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&_nc_gid=jNVOOAG5l0f-wL0Gz3HcjA&_nc_ss=7b789&_nc_ct=RQosPBUKFQwAAAA&oh=00_AQVH5fP0x4Oyy03a91ICy3Cc-qgQ-HT7aXyTwCo0Qw46SA&oe=6B137CE7",
    "DgJbAOVSAO1": "https://scontent.cdninstagram.com/v/t51.82787-15/928195740_2364161251103989_1866180709409556694_n.jpg?stp=dst-jpg_e35_s640x640_tt6&_nc_cat=104&ccb=7-5&_nc_sid=18de74&efg=eyJlZmdfdGFnIjoiQ0xJUFMuYmVzdF9pbWFnZV91cmxnZW4uQzMifQ%3D%3D&_nc_ohc=dl3Up4elG5IQ7kNvwEozk8_&_nc_oc=AdqXgoyd9qehKjNdlEg2XMwbyWMtEUnGyTa2X4v_LdZnLryZrzP9JWDmnU3hg4DFHbLQFnHKygIFU9QwkzLZ_zRa&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&_nc_gid=lD_-dKw1wwMfB5FxxKmV4Q&_nc_ss=7b789&_nc_ct=RQosPBUKFQwAAAA&oh=00_AQUe9rGaWyFkmU1X99WHnmFLIpYHZXOkS2ZXn4uzCPjIdg&oe=6B135C85",
    "DgInb2My5jK": "https://scontent.cdninstagram.com/v/t51.82787-15/928734152_1494118266117670_3888642323989958036_n.jpg?stp=dst-jpg_e35_s640x640_tt6&_nc_cat=106&ccb=7-5&_nc_sid=18de74&efg=eyJlZmdfdGFnIjoiQ0xJUFMuYmVzdF9pbWFnZV91cmxnZW4uQzMifQ%3D%3D&_nc_ohc=vQVlJ16Hh_IQ7kNvwFSt5MY&_nc_oc=Ado3FPJGM7y01TSpgrVsuWEJyFlcV5yUwqI5MNmIsz7nNcPSDYu2qMc6msusbR7ye_K5TT7J1MrcMdVgIIp7_rJc&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&_nc_gid=lD_-dKw1wwMfB5FxxKmV4Q&_nc_ss=7b789&_nc_ct=RQosPBUKFQwAAAA&oh=00_AQWiDK7NwhySrvOZ9Ak_KZogWXolIeVHbUBx_NWmo0MI0Q&oe=6B1385B9",
    "DgIm61ySAbl": "https://scontent.cdninstagram.com/v/t51.82787-15/924386814_2233990184180190_5260596340399789759_n.jpg?stp=dst-jpg_e35_s640x640_tt6&_nc_cat=109&ccb=7-5&_nc_sid=18de74&efg=eyJlZmdfdGFnIjoiQ0xJUFMuYmVzdF9pbWFnZV91cmxnZW4uQzMifQ%3D%3D&_nc_ohc=IzzD-QIk_okQ7kNvwGenvLs&_nc_oc=Adqg4xyUgQrn2GicbX1J72zHApY0BhBpgLsF20CJeqLPxgjM7A51nHCRr-iKpsv0D3T5_SOEWBNDqnOF4MEBDvzG&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&_nc_gid=lD_-dKw1wwMfB5FxxKmV4Q&_nc_ss=7b789&_nc_ct=RQosPBUKFQwAAAA&oh=00_AQWeQdIDpCLVbl0eJIfxHjemde8KNGyyZlUpxaya-6gVhw&oe=6B138725",
    "DgIl9DcS68L": "https://scontent.cdninstagram.com/v/t51.82787-15/928712686_1836964790825970_3285642413859116436_n.jpg?stp=dst-jpg_e35_s640x640_tt6&_nc_cat=109&ccb=7-5&_nc_sid=18de74&efg=eyJlZmdfdGFnIjoiQ0xJUFMuYmVzdF9pbWFnZV91cmxnZW4uQzMifQ%3D%3D&_nc_ohc=ZVvsHHAWxxcQ7kNvwEJp2pd&_nc_oc=AdowhM0BurYb0_fgKwxFS7Y4Yufd0pindKrHk96ldBotv6sPuoxba6Yp0HMQkhnRKtI97rpNmc5XZaELjPxIVVj1&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&_nc_gid=lD_-dKw1wwMfB5FxxKmV4Q&_nc_ss=7b789&_nc_ct=RQosPBUKFQwAAAA&oh=00_AQUIhq5m2lcpLH22JDWSjAe82qKyd1HcdC0zh8z7gzWXwA&oe=6B137840",
    "DgIlfihyfcC": "https://scontent.cdninstagram.com/v/t51.82787-15/928256394_1060295153749221_6511803024037734622_n.jpg?stp=dst-jpg_e35_s640x640_tt6&_nc_cat=109&ccb=7-5&_nc_sid=18de74&efg=eyJlZmdfdGFnIjoiQ0xJUFMuYmVzdF9pbWFnZV91cmxnZW4uQzMifQ%3D%3D&_nc_ohc=s6Mpk4_Qqo8Q7kNvwG-M2YM&_nc_oc=Adq_1zYoDUKhR42DQAL1C0RVjkuf5IChu6c2ekSHkx6JGfo-9pr9RSaJ5zEPnHPKEzzGdYuk-CegvQqb3Q-MzXqX&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&_nc_gid=lD_-dKw1wwMfB5FxxKmV4Q&_nc_ss=7b789&_nc_ct=RQosPBUKFQwAAAA&oh=00_AQUJFZSp8kyn73TqSqBlgI-DsXrqMuDkyMK-bUecW8Azcw&oe=6B13533A",
    "DgIklMxypxj": "https://scontent.cdninstagram.com/v/t51.82787-15/926992433_1175575348262791_2709283807745443039_n.jpg?stp=dst-jpg_e35_s640x640_tt6&_nc_cat=100&ccb=7-5&_nc_sid=18de74&efg=eyJlZmdfdGFnIjoiQ0xJUFMuYmVzdF9pbWFnZV91cmxnZW4uQzMifQ%3D%3D&_nc_ohc=GyIu-ivU2w0Q7kNvwGlz5ij&_nc_oc=Adqk6nR2ntM_Lc5KDGGHNf8Yfp6kVe9D38hIfGcMEmOYlwPciFpXv0frW3hptxNKZxVopA49vaTkUANr9BcLgx70&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&_nc_gid=lD_-dKw1wwMfB5FxxKmV4Q&_nc_ss=7b789&_nc_ct=RQosPBUKFQwAAAA&oh=00_AQVzP5w2p-ktndFEyaTl5bbDFnnqlsh-pcX-b5xP851xGw&oe=6B1356D3",
    "DgIjqtjyi64": "https://scontent.cdninstagram.com/v/t51.82787-15/926681879_1680334707105549_5511463711422832342_n.jpg?stp=dst-jpg_e35_s640x640_tt6&_nc_cat=103&ccb=7-5&_nc_sid=18de74&efg=eyJlZmdfdGFnIjoiQ0xJUFMuYmVzdF9pbWFnZV91cmxnZW4uQzMifQ%3D%3D&_nc_ohc=M9wx009P_8kQ7kNvwFKG690&_nc_oc=AdoxtRDF-NRj9Nt2DMupGAOhxkjf5lN0fdMT11e5GGTdrwxbG6thfusyGEVdoER2VS8wO6W9fG2cC_WDOjsUU9-C&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&_nc_gid=lD_-dKw1wwMfB5FxxKmV4Q&_nc_ss=7b789&_nc_ct=RQosPBUKFQwAAAA&oh=00_AQXAbfdv4FXOqSk2jWEIGgmJ7_Flx2zy3d8ptcoHx-K4YA&oe=6B13605A",
    "DgIjJv_yQJO": "https://scontent.cdninstagram.com/v/t51.82787-15/926413004_29846445098314656_6049693811140092799_n.jpg?stp=dst-jpg_e35_s640x640_tt6&_nc_cat=109&ccb=7-5&_nc_sid=18de74&efg=eyJlZmdfdGFnIjoiQ0xJUFMuYmVzdF9pbWFnZV91cmxnZW4uQzMifQ%3D%3D&_nc_ohc=Bicn4_ZOYq8Q7kNvwGhbzXI&_nc_oc=AdorNcEaPkVS-Xejgks5m5Vu-uW2FS0NkfcI--ionmFRLebvltmaEazjxGala0hblQwk86aE-4E9RyyxXT-lSaN_&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&_nc_gid=lD_-dKw1wwMfB5FxxKmV4Q&_nc_ss=7b789&_nc_ct=RQosPBUKFQwAAAA&oh=00_AQWXTQq6ks4qrAURiDb_Nu3la3pEedWgogoyomTdSXKQTA&oe=6B1365E9",
    "DgIipKqyLqf": "https://scontent.cdninstagram.com/v/t51.82787-15/927673721_1934017684231474_7696869373927296798_n.jpg?stp=dst-jpg_e35_s640x640_tt6&_nc_cat=103&ccb=7-5&_nc_sid=18de74&efg=eyJlZmdfdGFnIjoiQ0xJUFMuYmVzdF9pbWFnZV91cmxnZW4uQzMifQ%3D%3D&_nc_ohc=UraygY22h98Q7kNvwGxRH3d&_nc_oc=Adq4_2IlhUb8bNaQrZvu40g3cNO6wba05OIJedSaHLTC4rJ7C056qWKJ_fb3_Bll6cTPFTXlmj9-xR5hC5PO51NW&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&_nc_gid=lD_-dKw1wwMfB5FxxKmV4Q&_nc_ss=7b789&_nc_ct=RQosPBUKFQwAAAA&oh=00_AQWq_DdgfPRz5s9wUJToYIl2FKOXoV09NM3Oh_cPo00cFQ&oe=6B13715F",
    "DgIh5T3y5Cp": "https://scontent.cdninstagram.com/v/t51.82787-15/924067485_3546428992196152_7812540420838601738_n.jpg?stp=dst-jpg_e35_s640x640_tt6&_nc_cat=105&ccb=7-5&_nc_sid=18de74&efg=eyJlZmdfdGFnIjoiQ0xJUFMuYmVzdF9pbWFnZV91cmxnZW4uQzMifQ%3D%3D&_nc_ohc=sEofEgX-IP8Q7kNvwG3gPe_&_nc_oc=Ado0a_lBC5__PYQJehCKPo-g2AeBWbNpO6OBq-b3vp_DuDjyYoU7UmUo36VIK-_Co112ckxMDlXt-MAmI6qdqaDJ&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&_nc_gid=lD_-dKw1wwMfB5FxxKmV4Q&_nc_ss=7b789&_nc_ct=RQosPBUKFQwAAAA&oh=00_AQVetacdQm738vMRP6V8u9BwEjLlPXBGMm-SMh0c-BBL2Q&oe=6B136368",
    "DgIhWP1SANs": "https://scontent.cdninstagram.com/v/t51.82787-15/928788080_1127913736614211_3989523030638261413_n.jpg?stp=dst-jpg_e35_s640x640_tt6&_nc_cat=102&ccb=7-5&_nc_sid=18de74&efg=eyJlZmdfdGFnIjoiQ0xJUFMuYmVzdF9pbWFnZV91cmxnZW4uQzMifQ%3D%3D&_nc_ohc=7gUgtWtARfAQ7kNvwHkEZTm&_nc_oc=AdoVSKi1Gi38D7GEzcZhTNFI99XxS_bAjMPn5zNQGcu9bR-qOpQEaAIbuv0W1uSJys_LsdV-OzDmHVt4mTI6_EZK&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&_nc_gid=lD_-dKw1wwMfB5FxxKmV4Q&_nc_ss=7b789&_nc_ct=RQosPBUKFQwAAAA&oh=00_AQVZroAR5sQFBh0rpwFKlEMN7l1zUNnJuuZ_FSLrfdbgKg&oe=6B137ECC",
    "Df8XfhvBanQ": "https://scontent.cdninstagram.com/v/t51.71878-15/913461190_1618141012779482_8681659296013189223_n.jpg?stp=dst-jpg_e35_s640x640_tt6&_nc_cat=102&ccb=7-5&_nc_sid=18de74&efg=eyJlZmdfdGFnIjoiQ0xJUFMuYmVzdF9pbWFnZV91cmxnZW4uQzMifQ%3D%3D&_nc_ohc=rv5-iYM01Q4Q7kNvwGmk9Xr&_nc_oc=AdoI_WVvLJ5m9RvT-OMny6QBXhqH3_DJPyGRSJiNjzYJjIX2H_-E7Y6gNi_101dpVHZQJpz5CFEyy2SaMF6Zi1eQ&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&_nc_gid=lD_-dKw1wwMfB5FxxKmV4Q&_nc_ss=7b789&_nc_ct=RQosPBUKFQQAAAA&oh=00_AQW0YtadkPRLQrqYLyHd74HOmYKSXXoYCCDjF_ZA7o882A&oe=6B137BEF",
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Referer": "https://www.instagram.com/",
}

def download(url, dest):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as resp:
        dest.write_bytes(resp.read())

# Profile photo
try:
    p_raw = RAW_DIR / "profile.jpg"
    download(PROFILE_URL, p_raw)
    with Image.open(p_raw) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        im.save(IMG_DIR / "profile.webp", "WEBP", quality=86, method=6)
    print("Downloaded profile.webp")
except Exception as e:
    print("Profile download err:", e)

# Store location thumbnail
try:
    loc_raw = RAW_DIR / "DEPG5FnJgX8.jpg"
    download(URLS["DEPG5FnJgX8"], loc_raw)
    with Image.open(loc_raw) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        im.save(IMG_DIR / "store-location.webp", "WEBP", quality=84, method=6)
    print("Downloaded store-location.webp")
except Exception as e:
    print("Location download err:", e)

manifest = []
for idx, (code, title, category, alt) in enumerate(POSTS, start=1):
    url = URLS.get(code)
    if not url:
        continue
    raw_path = RAW_DIR / f"{code}.jpg"
    webp_name = f"look-{idx:02d}.webp"
    webp_path = IMG_DIR / webp_name
    try:
        download(url, raw_path)
        with Image.open(raw_path) as im:
            im = ImageOps.exif_transpose(im).convert("RGB")
            w, h = im.size
            im.save(webp_path, "WEBP", quality=82, method=6)
        manifest.append({
            "id": f"look-{idx:02d}",
            "code": code,
            "src": f"assets/img/{webp_name}",
            "width": w,
            "height": h,
            "sizeBytes": webp_path.stat().st_size,
            "title": title,
            "category": category,
            "alt": alt,
            "igUrl": f"https://www.instagram.com/rosiesboutique_shillong/reel/{code}/",
        })
    except Exception as e:
        print(f"FAIL {code}: {e}")

print(f"Downloaded {len(manifest)} lookbook images -> total {sum(m['sizeBytes'] for m in manifest)/1024:.1f} KB")

# Try downloading 3 fashion reels with yt-dlp and compressing to muted H.264 MP4s (total <= 2.3 MB)
REEL_CANDIDATES = [
    ("DgQRIwfz8N9", "reel-01", "Korean Tweed & Pleated Look"),
    ("DgQSkFYzmXM", "reel-02", "Crimson Draped Winter Capelet"),
    ("DgLJPmByhxK", "reel-03", "Belted Atelier Coat Dress"),
    ("DgQTG6_z45O", "reel-04", "Tailored Fur-Trim Overcoat"),
    ("DgNu-1FT3wf", "reel-05", "Pleated Tartan Mini Edit"),
]

reels_out = []
for code, slug, label in REEL_CANDIDATES:
    if len(reels_out) >= 3:
        break
    raw_mp4 = RAW_DIR / f"{slug}-raw.mp4"
    out_mp4 = VID_DIR / f"{slug}.mp4"
    poster_webp = VID_DIR / f"{slug}-poster.webp"
    url = f"https://www.instagram.com/reel/{code}/"
    r = subprocess.run(
        ["yt-dlp", "-f", "mp4/best[ext=mp4]/best", "--no-playlist", "-o", str(raw_mp4), url],
        capture_output=True, text=True, timeout=60
    )
    if r.returncode == 0 and raw_mp4.exists() and raw_mp4.stat().st_size > 10000:
        # Compress to 6s muted 540x960 H.264 <= 720 KB
        ff = subprocess.run([
            "ffmpeg", "-y", "-i", str(raw_mp4),
            "-t", "6", "-an",
            "-vf", "scale=480:-2:flags=lanczos,fps=24",
            "-c:v", "libx264", "-preset", "slow", "-crf", "28",
            "-maxrate", "720k", "-bufsize", "1440k",
            "-movflags", "+faststart", "-pix_fmt", "yuv420p",
            str(out_mp4)
        ], capture_output=True, text=True, timeout=60)
        if ff.returncode == 0 and out_mp4.exists():
            # Extract clean poster frame at 0.6s
            p_png = RAW_DIR / f"{slug}-poster.png"
            subprocess.run([
                "ffmpeg", "-y", "-ss", "0.6", "-i", str(out_mp4),
                "-frames:v", "1", str(p_png)
            ], capture_output=True, text=True, timeout=30)
            if p_png.exists():
                with Image.open(p_png) as pim:
                    pw, ph = pim.size
                    pim.convert("RGB").save(poster_webp, "WEBP", quality=82, method=6)
            else:
                pw, ph = 480, 854
            reels_out.append({
                "id": slug,
                "code": code,
                "title": label,
                "src": f"assets/video/{slug}.mp4",
                "poster": f"assets/video/{slug}-poster.webp",
                "width": pw,
                "height": ph,
                "sizeBytes": out_mp4.stat().st_size,
                "igUrl": url,
            })
            print(f"Reel OK {slug}: {out_mp4.stat().st_size/1024:.1f} KB")
    else:
        print(f"Reel skip {code}: {r.stderr.strip()[:200]}")

out_data = {
    "brand": {
        "name": "Rosie's Boutique Shillong",
        "handle": "@rosiesboutique_shillong",
        "followers": "42.7K",
        "posts": "1,196+",
        "bio": "Elevate your wardrobe with our curated collection of chic, timeless pieces",
        "address": "Above Shemphang Tent House, Opposite Mawrie Complex, near Rynjah Police Station, Rynjah, Shillong, Meghalaya 793006",
        "whatsapp": "7001957639",
        "whatsappIntl": "917001957639",
        "hours": "Mon–Sat, 10:00 AM – 8:00 PM (confirm holiday hours on WhatsApp)",
    },
    "looks": manifest,
    "reels": reels_out,
}
(PROJ / "research" / "media-manifest.json").write_text(json.dumps(out_data, indent=2), encoding="utf-8")
print("TOTAL REELS:", len(reels_out), f"({sum(r['sizeBytes'] for r in reels_out)/1024:.1f} KB)")
