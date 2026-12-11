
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

# Get the latest GBP to INR exchange rate
@st.cache_data(ttl=3600)
def get_exchange_rate():
    url = "https://open.er-api.com/v6/latest/GBP"
    response = requests.get(url, timeout=15)
    response.raise_for_status()

    result = response.json()

    if result.get("result") != "success":
        raise ValueError("Exchange rate unavailable")

    return result["rates"]["INR"]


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
        price_gbp = float(
            book.find("p", class_="price_color")
            .text.replace("£", "").replace("Â", "").strip()
        )

        data.append({
            "Title": book.h3.a["title"],
            "Price_GBP": price_gbp,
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
        with st.spinner("Scraping books and converting prices..."):
            df = scrape_books()

            exchange_rate = get_exchange_rate()

            # Convert GBP prices into INR
            df["Price_INR"] = (
                df["Price_GBP"] * exchange_rate
            ).round(2)

            st.session_state["books"] = df
            st.session_state["exchange_rate"] = exchange_rate

    except Exception as e:
        st.error(f"Scraping failed: {e}")


if "books" in st.session_state:
    df = st.session_state["books"]
    exchange_rate = st.session_state["exchange_rate"]

    st.success("Books scraped and prices converted successfully!")

    st.caption(
        f"Exchange rate used: £1 = ₹{exchange_rate:.2f}"
    )

    c1, c2, c3 = st.columns(3)

    c1.metric("Total Books", len(df))

    c2.metric(
        "Average Price",
        f"₹{df['Price_INR'].mean():,.2f}"
    )

    c3.metric(
        "Available Books",
        df["Availability"].str.contains(
            "In stock", case=False
        ).sum()
    )

    st.subheader("Extracted Book Details")

    display_df = df.copy()
    display_df["Price_INR"] = display_df["Price_INR"].apply(
        lambda price: f"₹{price:,.2f}"
    )

    st.dataframe(display_df, use_container_width=True)

    st.subheader("Book Price Analysis")

    chart_df = df.set_index("Title")[["Price_INR"]]
    st.bar_chart(chart_df)

    st.subheader("Download Dataset")

    st.download_button(
        "⬇️ Download CSV Dataset",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name="books_prices_in_inr.csv",
        mime="text/csv"
    )

else:
    st.info("Click 'Scrape Books Now' to extract book details.")
