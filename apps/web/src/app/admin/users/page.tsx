"use client";

import { useState } from "react";
import { Badge, Input, PageHeader, TableShell } from "@/components/ui";
import { EmptyState, ErrorState, LoadingState } from "@/components/orbita/primitives";
import { errorMessage } from "@/lib/api";
import { useAdminUserUpdate, useAdminUsers } from "@/lib/hooks";
import { useMe } from "@/lib/auth";
import { formatDate } from "@/lib/utils";

export default function AdminUsersPage() {
  const [search, setSearch] = useState("");
  const [term, setTerm] = useState("");
  const users = useAdminUsers(term);
  const update = useAdminUserUpdate();
  const { data: me } = useMe();
  const items = users.data?.items ?? [];

  return (
    <>
      <PageHeader
        eyebrow="Users"
        title="Accounts and roles"
        description="Roles are stored server-side; this table mirrors the API. Your own admin role cannot be removed from here."
        actions={
          <form
            className="flex gap-2"
            onSubmit={(event) => {
              event.preventDefault();
              setTerm(search.trim());
            }}
          >
            <label htmlFor="user-search" className="sr-only">
              Search users
            </label>
            <Input
              id="user-search"
              placeholder="Email or name"
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              className="w-48 text-xs"
            />
            <button type="submit" className="btn btn-secondary btn-sm">
              Search
            </button>
          </form>
        }
      />

      {update.isError ? <ErrorState title="Update failed" message={errorMessage(update.error)} /> : null}

      {users.isPending ? (
        <LoadingState label="Loading users" rows={6} />
      ) : users.isError ? (
        <ErrorState title="Users unavailable" message={errorMessage(users.error)} />
      ) : items.length === 0 ? (
        <EmptyState
          title="No users matched"
          description={term ? `Nothing matched “${term}”.` : "No accounts are registered yet."}
        />
      ) : (
        <>
          <TableShell>
            <table className="table">
              <caption className="sr-only">Registered accounts with roles and status</caption>
              <thead>
                <tr>
                  <th scope="col">User</th>
                  <th scope="col">Roles</th>
                  <th scope="col">Status</th>
                  <th scope="col">Joined</th>
                  <th scope="col" className="text-right">
                    Actions
                  </th>
                </tr>
              </thead>
              <tbody>
                {items.map((user) => {
                  const isSelf = user.id === me?.id;
                  const isAdmin = user.roles.includes("admin");
                  return (
                    <tr key={user.id}>
                      <td>
                        <span className="block text-fg">{user.full_name}</span>
                        <span className="block font-mono text-[0.65rem] text-fg-2">{user.email}</span>
                      </td>
                      <td>
                        <div className="flex flex-wrap gap-1">
                          {user.roles.map((role) => (
                            <Badge key={role} tone={role === "admin" ? "accent" : "default"}>
                              {role}
                            </Badge>
                          ))}
                        </div>
                      </td>
                      <td>
                        <Badge tone={user.is_active ? "success" : "danger"}>
                          {user.is_active ? "active" : "disabled"}
                        </Badge>
                      </td>
                      <td className="tabular text-xs text-fg-2">{formatDate(user.created_at)}</td>
                      <td>
                        <div className="flex flex-wrap justify-end gap-1">
                          <button
                            type="button"
                            className="btn btn-ghost btn-sm"
                            disabled={update.isPending || isSelf}
                            title={isSelf ? "You cannot change your own access here" : undefined}
                            onClick={() => update.mutate({ id: user.id, body: { is_active: !user.is_active } })}
                          >
                            {user.is_active ? "Disable" : "Enable"}
                          </button>
                          <button
                            type="button"
                            className="btn btn-ghost btn-sm"
                            disabled={update.isPending || isSelf}
                            title={isSelf ? "You cannot change your own access here" : undefined}
                            onClick={() =>
                              update.mutate({
                                id: user.id,
                                body: { roles: isAdmin ? ["user"] : ["user", "admin"] },
                              })
                            }
                          >
                            {isAdmin ? "Remove admin" : "Make admin"}
                          </button>
                        </div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </TableShell>
          <p className="micro mt-3 text-fg-2">
            {items.length} of {users.data?.total ?? items.length} accounts
          </p>
        </>
      )}
    </>
  );
}
