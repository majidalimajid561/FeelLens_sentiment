
import pandas as pd
import streamlit as st
import requests

# ==========================================
# 1. CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Customer Voice Analytics",
    page_icon="📊",
    layout="wide"
)

SINGLE_API = "http://localhost:8000/prediction"
BATCH_API = "http://localhost:8000/batch_prediction"


# ==========================================
# 2. REUSABLE API FUNCTIONS
# ==========================================

def predict_single_review(review):

    payload = {"text": review}

    response = requests.post(
        SINGLE_API,
        json=payload,
        timeout=60
    )
    response.raise_for_status()

    return response.json()


def predict_batch_reviews(reviews):

    payload = {"reviews": reviews}

    response = requests.post(
        BATCH_API,
        json=payload,
        timeout=120)
    response.raise_for_status()

    return response.json()


# ==========================================
# 3. SINGLE REVIEW ANALYSIS
# ==========================================

def single_review_section():

    st.subheader("Analyze a Single Review")

    review = st.text_input(
        "Enter your customer review",
        placeholder="Write a customer review here..."
    )

    if st.button("Analyze Review"):

        if not review.strip():
            st.warning("Please enter a review.")
            return

        try:
            result = predict_single_review(review)

            st.success(
                f"Predicted emotion: "
                f"{result['predict_emotion']} "
                f"{result['emoji']}"
            )

        except requests.exceptions.RequestException as e:
            st.error(f"API connection error: {e}")

        except (KeyError, ValueError) as e:
            st.error(f"Unexpected API response: {e}")


# ==========================================
# 4. CSV ANALYSIS
# ==========================================

def csv_analysis_section():
    st.subheader("Analyze Customer Reviews in Bulk")

    uploaded_file = st.file_uploader(
        "Upload your customer reviews CSV",
        type=["csv"]
    )

    if uploaded_file is None:
        st.info("Upload a CSV file to get started.")
        return

    try:
        df = pd.read_csv(uploaded_file)

    except Exception as e:
        st.error(f"Could not read CSV file: {e}")
        return

    if df.empty:
        st.warning("The uploaded CSV is empty.")
        return

    st.write("### Uploaded Customer Reviews")
    st.dataframe(df, width='stretch')

    review_column = st.selectbox(
        "Select the customer review column",
        options=df.columns
    )

        # STEP 1: Initialize session state
    if "results_df" not in st.session_state:
        st.session_state["results_df"] = None

    if st.button("Analyze All Reviews"):
        # Remove missing and blank reviews
        valid_mask = (df[review_column].notna() & df[review_column].astype(str).str.strip().ne(""))
        reviews_list = (df.loc[valid_mask,review_column].astype(str).tolist())

        if not reviews_list:
            st.warning("No valid customer reviews found.")
            return

        try:
            with st.spinner("Analyzing customer reviews..."):

                result = predict_batch_reviews(reviews_list)

                # Current backend response key
                predictions = result["prediction"]

                if len(predictions) != len(reviews_list):
                    raise ValueError(
                        "Number of predictions does not match "
                        "the number of reviews."
                    )

                # Extract prediction information
                emotions = [
                    item["emotion"] for item in predictions
                ]

                emojis = [
                    item["emoji"] for item in predictions
                ]

                scores = [
                    item["confidnece"] for item in predictions
                ]

                # Add prediction results to original DataFrame
                df["predicted_emotion"] = None
                df["emotion_emoji"] = None
                df["prediction_score"] = None

                df.loc[valid_mask, "predicted_emotion"] = emotions
                df.loc[valid_mask, "emotion_emoji"] = emojis
                df.loc[valid_mask, "prediction_score"] = scores
                results_df = df.loc[valid_mask].copy()
                st.session_state["results_df"] = results_df
                
                st.success("Customer review analysis completed!")

            st.write("### Analysis Results")

            st.dataframe(df,width='stretch')

            # Download analyzed results
            csv_data = df.to_csv(index=False).encode("utf-8")

            st.download_button(
                label="Download Analysis CSV",
                data=csv_data,
                file_name="customer_voice_analysis.csv",
                mime="text/csv"
            )

        except requests.exceptions.RequestException as e:
            st.error(f"API connection error: {e}")

        except (KeyError, ValueError) as e:
            st.error(f"Result processing error: {e}")
        

    if st.session_state["results_df"] is not None:
        results_df = st.session_state["results_df"]
        # ==========================================
        # KPI CALCULATIONS
        # ==========================================
        # 1. Total reviews analyzed
        total_reviews = len(results_df)
        # 2. Count each emotion
        emotion_counts = results_df["predicted_emotion"].value_counts()
        # Find the most common emotion
        most_common_emotion = emotion_counts.idxmax()
        # 3. Calculate average confidence
        average_confidence = pd.to_numeric(results_df["prediction_score"],errors="coerce").mean()
        # 4. Count different emotion categories
        different_emotions = len(emotion_counts)
        st.subheader("Customer Feedback Overview")
        col1,col2,col3,col4=st.columns(4)
        with col1:  st.markdown(
        f'<p style="color:#1E88E5; font-size:24px; font-weight:bold;">{total_reviews}</p>'
        f'<p style="color:#666; font-size:18px;">Total Reviews</p>', 
        unsafe_allow_html=True)
        with col2:  st.markdown(
        f'<p style="color:#D81B60; font-size:24px; font-weight:bold;">{most_common_emotion.title()}</p>'
        f'<p style="color:#666; font-size:18px;">Most Common Emotion</p>', unsafe_allow_html=True)
        with col3:   st.markdown(
        f'<p style="color:#009F40; font-size:24px; font-weight:bold;">{average_confidence:.1%}</p>'
        f'<p style="color:#666; font-size:18px;">Average Confidence</p>',unsafe_allow_html=True)
        with col4:  st.markdown(
        f'<p style="color:#FFB300; font-size:24px; font-weight:bold;">{different_emotions}</p>'
        f'<p style="color:#666; font-size:18px;">Different Emotions</p>',unsafe_allow_html=True)
        counts=results_df['predicted_emotion'].value_counts()
        # 1. Title for your app

        st.subheader("Emotion Distribution")
        # 2. Display the native bar chart
        st.bar_chart(counts)
        
# ==========================================
# REVIEW EXPLORER
# ==========================================

        st.subheader("Explore Customer Reviews")

        # Get available emotions
        available_emotions = sorted(results_df["predicted_emotion"].dropna().unique().tolist())

        # Add All option
        emotion_options = ["All"] + available_emotions

        # Create emotion filter
        selected_emotion = st.selectbox("Filter reviews by emotion",options=emotion_options)

       # Filter reviews
        if selected_emotion == "All":
            filtered_df = results_df
        else:
            filtered_df = results_df[results_df["predicted_emotion"] == selected_emotion]
                    # Display filtered results
        st.write(f"Reviews found: {len(filtered_df)}")
        st.dataframe(filtered_df,use_container_width=True)
            



# ==========================================
# 5. MAIN APPLICATION
# ==========================================

def main():

    st.title("📊 Customer Voice Analytics")

    st.markdown(
        "Analyze customer feedback using Deep Learning "
        "and understand the emotions behind customer reviews."
    )

    single_tab, csv_tab = st.tabs(
        ["Single Review Analysis", "CSV Analytics"]
    )

    with single_tab:
        single_review_section()

    with csv_tab:
        csv_analysis_section()


if __name__ == "__main__":
    main()









