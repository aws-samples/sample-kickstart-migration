/** @type {import('next').NextConfig} */
const nextConfig = {
    output: 'export',
    distDir: 'dist',
    eslint: {
        // Warning: This allows production builds to successfully complete even if
        // your project has ESLint errors.
        ignoreDuringBuilds: true,
    },
    images: {
        loader: 'custom',
        loaderFile: './loader.js',
    },
    env: {
        STAGE : process.env.STAGE,
        API_GW_BASE_URL: process.env.API_GW_BASE_URL,
        COGNITO_REDIRECT_URL : process.env.COGNITO_REDIRECT_URL,
        USER_POOL_ID : process.env.USER_POOL_ID,
        USER_POOL_WEB_CLIENT_ID : process.env.USER_POOL_WEB_CLIENT_ID,
        REGION : process.env.REGION,
    },
}

module.exports = nextConfig
