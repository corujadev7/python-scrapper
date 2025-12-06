from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from bs4 import BeautifulSoup
import time
import csv
import re
import sys
options = Options()
options.add_argument("--headless")



if len(sys.argv) < 3:
    print("\n" + "="*50)
    print(" ERRO: URL DO WEBSITE  E NOME DO ARQUIVO .csv SÃO OBRIGATÓRIAS!")
    print("="*50)
    print("\nComo usar:")
    print("python seu_script.py https://www.exemplo.com.br csv_filename.csv")
    print("\nExemplo:")
    print("python seu_script.py https://www.revendainfantil.com.br/roupas-para-meninas  roupas_meninas.csv")
    print("\n" + "="*50)
    sys.exit(1)  # Sai do programa com código de erro
website_url = sys.argv[1]
driver = webdriver.Chrome(options=options)
driver.get(website_url)

time.sleep(3)  # esperar o React carregar

soup = BeautifulSoup(driver.page_source, "html.parser")

products = soup.find("ul", class_="product-list")

product_item= products.find_all("li")
products_adress= []

for item in product_item:
    product_link = item.find("a")["href"]
    original_link = "https://www.revendainfantil.com.br" + product_link
    

    products_adress.append(original_link)
    
#agora código para entrar em cada produto e pegar descrição, imagens, preços e etc..

csv_filename = sys.argv[2]

with open(csv_filename, "w", newline="", encoding="utf-8") as csvfile:
    
    writer = csv.writer(csvfile)
    
    # Cabeçalho Shopify
    writer.writerow([
         "Handle", "Title", "Body (HTML)", "Vendor", "Type", "Tags", "Published",
        "Option1 Name", "Option1 Value",
        "Option2 Name", "Option2 Value",
        "Variant Price", "Image Src"
    ])
    for i in products_adress:
        print("Scraping:", i)
        driver = webdriver.Chrome(options=options)
        driver.get(i)
        time.sleep(3)
        
        soup = BeautifulSoup(driver.page_source, "html.parser")
        title = soup.find('h1').get_text(strip=True)
        print(title)
        #-------------------------------------
        #preço
        #---------------------------------
        price_tag = soup.find('div', class_="price-big")
        price = price_tag.get_text(strip=True).replace("R$", "").replace(",", ".") if price_tag else "0"
        
        
        #print(price)
        #---------------------------------
        #DESCRIPTION
        #-----------------------------
        description = soup.find('div', class_="content")
        #print(description)
       
            
            #handle do shopify
        handle = re.sub(r'[^a-z0-9\-]', '', title.lower().replace(" ", "-"))
        
        
        #aqui vou pegar os dados do size e colores dos produtos
        
        #color
        color_options = []
        size_options = []
        attributes= soup.find_all("div", class_="deriva-nome")
        
        colors = set()
        sizes = []
        
        for attr in attributes:
            text = attr.get_text(strip=True)
            if text.startswith("Cor:"):
                color = text.replace("Cor:", "").strip()
                if color and color not in colors:
                    colors.add(color)
        
            elif text.startswith("Tamanho:"):
                size = text.replace("Tamanho:", "").strip()
                if size and size not in sizes:
                     sizes.append(size)
     
        color_options = list(colors)
        size_options = sizes
        
         # Se ainda não encontrou cores ou tamanhos, define valores padrão
        if not color_options:
            color_options = ["Único"]
        if not size_options:
            size_options = ["Único"]
        
        print(f"  Cores encontradas: {color_options}")
        print(f"  Tamanhos encontrados: {size_options}")
     
        # --- Marca ---
        vendor="shopify"

        # --- Tipo ---
        product_type = i.split("/")[3]
         #---------------------------------
        #IMAGENS
        #-----------------------------
        
        all_images = soup.find_all('figure', class_="swiper-wrapper-img")
        
        images_urls = []    
        for images in all_images:
            img = images.find("img")
            images_urls.append(img["data-src-max"])
            
                
        
         # CRIAÇÃO DAS VARIANTES - apenas combinações existentes
        # Se o produto tem seleção de cor e tamanho
        if len(color_options) > 1 or len(size_options) > 1:
            first_variant = True
            
            # Criar todas as combinações possíveis de cores e tamanhos
            for color in color_options:
                for size in size_options:
                    if first_variant:
                        # Primeira linha com todos os dados do produto
                        writer.writerow([
                            handle,
                            title,
                            description,
                            vendor,
                            product_type,
                            "",
                            "TRUE",
                            "Color", color,
                            "Size", size,
                            price,
                            images_urls[0] if images_urls else ""
                        ])
                        first_variant = False
                    else:
                        # Linhas seguintes apenas com variantes
                        writer.writerow([
                            handle,
                            "",
                            "",
                            "",
                            "",
                            "",
                            "",
                            "Color", color,
                            "Size", size,
                            price,
                            ""
                        ])
        else:
            # Produto sem variações (apenas uma cor e um tamanho)
            writer.writerow([
                handle,
                title,
                description,
                vendor,
                product_type,
                "",
                "TRUE",
                "", color_options[0] if color_options else "",
                "", size_options[0] if size_options else "",
                price,
                images_urls[0] if images_urls else ""
            ])
        
        # ADICIONAR IMAGENS EXTRAS DO PRODUTO
        if len(images_urls) > 1:
            for img in images_urls[1:]:
                writer.writerow([
                    handle,
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    img
                ])
        
        # Fecha o driver atual
        driver.quit()
        print(f"  ✓ Produto processado\n")

print(f"Arquivo criado: {csv_filename}")
print(f"Total de produtos processados: {len(products_adress)}")