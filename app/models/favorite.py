"""Favorite domain class (SRS 10.2): links a student to a saved resource."""


class Favorite:
    def __init__(self, user_id, resource_id, added_at=None):
        self.user_id = user_id
        self.resource_id = resource_id
        self.added_at = added_at

    @classmethod
    def from_row(cls, row):
        if row is None:
            return None
        return cls(row["user_id"], row["resource_id"], row["added_at"])

    # The SRS operations save()/remove() are executed by FavoriteRepository so
    # the domain object stays free of SQL.
    def __repr__(self):
        return "<Favorite user=%s resource=%s>" % (self.user_id, self.resource_id)
