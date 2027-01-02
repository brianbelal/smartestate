from cookie_consent.cache import delete_cache
from cookie_consent.models import Cookie, CookieGroup
from django.test import TestCase
from django.urls import reverse


class HomePageTests(TestCase):
    def setUp(self):
        self.addCleanup(delete_cache)

    def test_home_without_optional_cookies(self):
        response = self.client.get(reverse("home"))

        self.assertTemplateUsed(response, "smartestate/home.html")
        self.assertNotContains(response, "cookie-consent__cookie-bar")

    def test_cookie_bar_only_shows_for_pending_groups(self):
        group = CookieGroup.objects.create(varname="analytics", name="Analytics")
        Cookie.objects.create(cookiegroup=group, name="visitor")

        response = self.client.get(reverse("home"))
        self.assertContains(response, "cookie-consent__cookie-bar")
        self.assertContains(response, "cookie_consent/cookiebar.module.js")
        self.assertContains(response, reverse("cookie_consent_status"))
        self.assertContains(response, "cookie-consent__accept")
        self.assertContains(response, "cookie-consent__decline")

        self.client.post(
            reverse("cookie_consent_decline"), {"cookie_groups": [group.varname]}
        )
        response = self.client.get(reverse("home"))
        self.assertNotContains(response, "cookie-consent__cookie-bar")
