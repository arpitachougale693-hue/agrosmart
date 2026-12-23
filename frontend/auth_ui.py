"""Login, Sign-Up, and Logout views for the AGROSMART Streamlit frontend."""

from __future__ import annotations

import html

import streamlit as st

from backend.auth import authenticate_user, register_user
from backend.i18n import LANGUAGES, t


def _render_language_picker() -> str:
    """Top-right language selector shared by Login and Logout pages."""
    if "selected_lang" not in st.session_state:
        st.session_state["selected_lang"] = "en"
    _, lang_col = st.columns([4, 1.3])
    with lang_col:
        return st.selectbox(
            "Language / ಭಾಷೆ / भाषा",
            options=list(LANGUAGES.keys()),
            key="selected_lang",
            format_func=lambda code: LANGUAGES[code],
        )


def _complete_login(user: dict) -> None:
    st.session_state["authenticated"] = True
    st.session_state["user"] = user
    st.session_state["logged_out"] = False
    st.session_state.pop("last_logged_out_name", None)
    st.rerun()


def perform_logout() -> None:
    """Clear authenticated session state and navigate to the Logout page."""
    user = st.session_state.get("user") or {}
    st.session_state["last_logged_out_name"] = user.get("full_name") or user.get("username") or ""
    st.session_state["authenticated"] = False
    st.session_state["user"] = None
    st.session_state["logged_out"] = True
    st.session_state.pop("last_result", None)
    st.session_state.pop("last_payload", None)
    st.session_state.pop("live_location_info", None)
    st.session_state.pop("last_gps_ts", None)
    st.rerun()


def render_login_page() -> None:
    """Render the centered AGROSMART Login / Create Account page."""
    lang = _render_language_picker()

    _, center_col, _ = st.columns([1.2, 2.0, 1.2])
    with center_col:
        st.markdown(
            f"""
            <div style="text-align:center; padding: 1.5rem 0 0.75rem 0;">
                <div style="font-size: 2.6rem;">🌱</div>
                <h1 style="margin: 0.25rem 0 0.25rem 0;">{t('auth_login_title', lang)}</h1>
                <p style="color: #6b7280; margin: 0;">{t('auth_login_subtitle', lang)}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        tab_login, tab_signup = st.tabs([t("auth_tab_login", lang), t("auth_tab_signup", lang)])

        with tab_login:
            with st.form("agrosmart_login_form", clear_on_submit=False):
                username = st.text_input(t("auth_username", lang), placeholder="farmer")
                password = st.text_input(t("auth_password", lang), type="password", placeholder="••••••••")
                submitted = st.form_submit_button(
                    t("auth_login_btn", lang),
                    type="primary",
                    use_container_width=True,
                )

            if submitted:
                user = authenticate_user(username, password)
                if user is not None:
                    _complete_login(user)
                else:
                    st.error(t("auth_err_invalid", lang))

            st.info(t("auth_demo_hint", lang))

        with tab_signup:
            with st.form("agrosmart_signup_form", clear_on_submit=False):
                new_full_name = st.text_input(t("auth_fullname", lang), placeholder="Ramesh Kumar")
                new_username = st.text_input(t("auth_username", lang), placeholder="ramesh")
                new_password = st.text_input(t("auth_password", lang), type="password", placeholder="min 6 characters")
                confirm_password = st.text_input(t("auth_confirm_password", lang), type="password")
                signup_submitted = st.form_submit_button(
                    t("auth_signup_btn", lang),
                    type="primary",
                    use_container_width=True,
                )

            if signup_submitted:
                if new_password != confirm_password:
                    st.error(t("auth_err_password_mismatch", lang))
                else:
                    ok, msg_key = register_user(new_username, new_full_name, new_password)
                    if ok:
                        user = authenticate_user(new_username, new_password)
                        st.success(t(msg_key, lang))
                        if user is not None:
                            _complete_login(user)
                    else:
                        st.error(t(msg_key, lang))


def render_logout_page() -> None:
    """Render the dedicated Logout confirmation page."""
    lang = _render_language_picker()
    departed_name = html.escape(st.session_state.get("last_logged_out_name", ""))

    _, center_col, _ = st.columns([1.2, 2.0, 1.2])
    with center_col:
        st.markdown(
            f"""
            <div style="text-align:center; padding: 2.5rem 1rem 1.5rem 1rem; border-radius: 14px; border: 1px solid rgba(128,128,128,0.25); margin-top: 1rem;">
                <div style="font-size: 3rem;">👋</div>
                <h1 style="margin: 0.5rem 0 0.25rem 0;">{t('auth_logout_title', lang)}</h1>
                {f'<p style="font-weight: 600; margin: 0.25rem 0;">{departed_name}</p>' if departed_name else ''}
                <p style="color: #6b7280; margin: 0.75rem auto 0 auto; max-width: 440px;">{t('auth_logout_message', lang)}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.write("")
        if st.button(t("auth_back_to_login", lang), type="primary", use_container_width=True):
            st.session_state["logged_out"] = False
            st.session_state.pop("last_logged_out_name", None)
            st.rerun()
