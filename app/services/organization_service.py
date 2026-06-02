import re
from ..models.organization import Organization
from ..repositories.organization_repository import OrganizationRepository


class OrganizationService:
    def __init__(self):
        self.org_repo = OrganizationRepository()

    def create(self, name: str, **kwargs) -> Organization:
        slug = self._generate_slug(name)
        org = Organization(name=name, slug=slug, **kwargs)
        return self.org_repo.save(org)

    def update(self, org: Organization, **kwargs) -> Organization:
        for key, value in kwargs.items():
            if hasattr(org, key) and value is not None:
                setattr(org, key, value)
        return self.org_repo.save(org)

    def deactivate(self, org: Organization) -> Organization:
        org.is_active = False
        return self.org_repo.save(org)

    def activate(self, org: Organization) -> Organization:
        org.is_active = True
        return self.org_repo.save(org)

    def get_paginated(self, page: int, per_page: int, search: str = None):
        return self.org_repo.get_paginated(page, per_page, search)

    def get_all_active(self):
        return self.org_repo.get_active()

    def get_by_id(self, org_id: int):
        return self.org_repo.get_by_id(org_id)

    def _generate_slug(self, name: str) -> str:
        slug = re.sub(r"[^a-z0-9]+", "-", name.lower().strip()).strip("-")
        original_slug = slug
        counter = 1
        while self.org_repo.slug_exists(slug):
            slug = f"{original_slug}-{counter}"
            counter += 1
        return slug
