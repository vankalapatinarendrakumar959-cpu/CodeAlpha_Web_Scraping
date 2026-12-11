
import streamlit as st
import pandas as pd
import requests
from bs4 import BeautifulSoup

st.set_page_config(
    page_title="Books Scraper",
    page_icon="📚",
    layout="wide"
)

st.title("📚 Books Data Web Scraper")
st.write("Extract book titles, prices, ratings and availability.")

def scrape_books():
    url = "https://books.toscrape.com/catalogue/page-1.html"
    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    response = requests.get(
        url, headers=headers, timeout=20
    )
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    books = soup.find_all("article", class_="product_pod")

    data = []

    for book in books:
        data.append({
            "Title": book.h3.a["title"],
            "Price": float(
                book.find("p", class_="price_color")
                .text.replace("£", "").replace("Â", "")
            ),
            "Rating": book.find(
                "p", class_="star-rating"
            )["class"][1],
            "Availability": book.find(
                "p", class_="availability"
            ).text.strip()
        })

    return pd.DataFrame(data)

if st.button("🔍 Scrape Books Now"):
    try:
        with st.spinner("Scraping books..."):
            df = scrape_books()
            df.to_csv("extracted_books_dataset.csv", index=False)
            st.session_state["books"] = df
    except Exception as e:
        st.error(f"Scraping failed: {e}")

if "books" in st.session_state:
    df = st.session_state["books"]

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Books", len(df))
    c2.metric("Average Price", f"£{df['Price'].mean():.2f}")
    c3.metric("Available Books",
              df["Availability"].str.contains(
                  "In stock", case=False
              ).sum())

    st.subheader("Extracted Book Details")
    st.dataframe(df, use_container_width=True)

    st.subheader("Book Price Analysis")
    st.bar_chart(df.set_index("Title")["Price"])

    st.download_button(
        "⬇️ Download CSV Dataset",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name="extracted_books_dataset.csv",
        mime="text/csv"
    )
else:
    st.info("Click 'Scrape Books Now' to extract book details.")
