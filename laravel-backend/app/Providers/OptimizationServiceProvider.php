<?php

namespace App\Providers;

use App\Services\Engines\GeminiEngineService;
use App\Services\Engines\GrokEngineService;
use App\Services\Engines\NonAIEngineService;
use App\Services\Engines\OpenRouterEngineService;
use App\Services\JDParserService;
use App\Services\OptimizationService;
use App\Services\ResumeParserService;
use Illuminate\Support\ServiceProvider;

/**
 * Registers all resume optimization services as singletons
 * in Laravel's IoC container.
 *
 * Add this to config/app.php providers array (Laravel 10)
 * or bootstrap/providers.php (Laravel 11).
 */
class OptimizationServiceProvider extends ServiceProvider
{
    public function register(): void
    {
        // Core parsing services
        $this->app->singleton(ResumeParserService::class);
        $this->app->singleton(JDParserService::class);

        // Engines — each is independent and plug-and-play
        $this->app->singleton(NonAIEngineService::class, function ($app) {
            return new NonAIEngineService(
                $app->make(ResumeParserService::class)
            );
        });

        $this->app->singleton(GrokEngineService::class, function () {
            return new GrokEngineService();
        });

        $this->app->singleton(GeminiEngineService::class, function () {
            return new GeminiEngineService();
        });

        $this->app->singleton(OpenRouterEngineService::class, function () {
            return new OpenRouterEngineService();
        });

        // Main orchestrator
        $this->app->singleton(OptimizationService::class, function ($app) {
            return new OptimizationService(
                $app->make(ResumeParserService::class),
                $app->make(JDParserService::class),
                $app->make(NonAIEngineService::class),
                $app->make(GrokEngineService::class),
                $app->make(GeminiEngineService::class),
                $app->make(OpenRouterEngineService::class),
            );
        });
    }

    public function boot(): void
    {
        // Nothing to boot
    }
}