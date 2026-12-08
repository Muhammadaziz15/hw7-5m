from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Game, Note


class NoteAPITests(APITestCase):
    def setUp(self):
        user_model = get_user_model()
        self.owner = user_model.objects.create_user(username="note-owner", password="test-pass")
        self.other_user = user_model.objects.create_user(username="other-user", password="test-pass")
        self.game = Game.objects.create(title="Test game")
        self.note = Note.objects.create(
            text="My note",
            game=self.game,
            owner=self.owner,
        )
        self.url = "/api/notes/"
        self.client.force_authenticate(self.owner)

    def test_owner_can_create_list_update_and_delete_notes(self):
        response = self.client.post(
            self.url,
            {"text": "Another note", "game": self.game.id},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["owner"], self.owner.id)

        list_response = self.client.get(self.url)
        self.assertEqual(list_response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(list_response.data["results"]), 2)

        detail_url = f"{self.url}{response.data['id']}/"
        update_response = self.client.patch(
            detail_url,
            {"text": "Updated note"},
            format="json",
        )
        self.assertEqual(update_response.status_code, status.HTTP_200_OK)
        self.assertEqual(update_response.data["text"], "Updated note")

        delete_response = self.client.delete(detail_url)
        self.assertEqual(delete_response.status_code, status.HTTP_204_NO_CONTENT)

    def test_user_cannot_access_another_users_note(self):
        self.client.force_authenticate(self.other_user)

        list_response = self.client.get(self.url)
        detail_response = self.client.get(f"{self.url}{self.note.id}/")

        self.assertEqual(list_response.status_code, status.HTTP_200_OK)
        self.assertEqual(list_response.data["results"], [])
        self.assertEqual(detail_response.status_code, status.HTTP_404_NOT_FOUND)

    def test_user_cannot_modify_or_delete_another_users_note(self):
        self.client.force_authenticate(self.other_user)
        detail_url = f"{self.url}{self.note.id}/"

        update_response = self.client.patch(
            detail_url,
            {"text": "Hijacked"},
            format="json",
        )
        delete_response = self.client.delete(detail_url)

        self.assertEqual(update_response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(delete_response.status_code, status.HTTP_404_NOT_FOUND)
        self.note.refresh_from_db()
        self.assertEqual(self.note.text, "My note")

    def test_all_note_operations_require_authentication(self):
        self.client.force_authenticate(user=None)
        detail_url = f"{self.url}{self.note.id}/"
        requests = (
            self.client.get(self.url),
            self.client.post(self.url, {"text": "Unauthenticated", "game": self.game.id}),
            self.client.get(detail_url),
            self.client.patch(detail_url, {"text": "Unauthenticated"}),
            self.client.delete(detail_url),
        )

        for response in requests:
            self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)