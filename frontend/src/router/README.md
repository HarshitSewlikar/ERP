One route file per module goes here (`admin.routes.tsx`, `materials.routes.tsx`, `sales.routes.tsx`,
`mis.routes.tsx`), each route carrying `handle: {auth, module, menuCode}`. They arrive with the menu tree API in
Milestone 3; until then `app/router.tsx` holds the sign-in routes.
