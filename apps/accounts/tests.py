from django.test import TestCase
from .models import Organization, ReceiverProfile, User


class AccountModelTests(TestCase):
    def test_new_organization_starts_pending_verification(self):
        organization = Organization.objects.create(
            name="Neighbourhood Kitchen",
            organization_type=Organization.Type.RECEIVER,
        )

        self.assertEqual(
            organization.verification_status,
            Organization.VerificationStatus.PENDING,
        )

    def test_user_can_belong_to_an_organization(self):
        organization = Organization.objects.create(
            name="Corner Cafe",
            organization_type=Organization.Type.DONOR,
        )
        user = User.objects.create_user(
            username="samira",
            email="samira@example.test",
            password="a-temporary-test-password",
            role=User.Role.DONOR,
            organization=organization,
        )

        self.assertEqual(user.organization, organization)
        self.assertIn(user, organization.members.all())

    def test_receiver_profile_is_one_per_organization(self):
        organization = Organization.objects.create(
            name="Community Table",
            organization_type=Organization.Type.RECEIVER,
        )
        profile = ReceiverProfile.objects.create(
            organization=organization,
            maximum_pickup_servings=80,
        )

        self.assertEqual(organization.receiver_profile, profile)
        self.assertEqual(profile.maximum_pickup_servings, 80)
