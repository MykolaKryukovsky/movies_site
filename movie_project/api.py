from ninja import NinjaAPI


api = NinjaAPI(
    title="Movie Collection Production API",
    version="1.3.0"
)

api.add_router("/auth", "movies.router.auth_router")
api.add_router("/", "movies.router.movie_router")
api.add_router("/blog", "blog.router.blog_router")
