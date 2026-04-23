<?php

namespace App\Http\Requests;

use Illuminate\Foundation\Http\FormRequest;

class OptimizeResumeRequest extends FormRequest
{
    public function authorize(): bool
    {
        // Authorization is handled by auth:sanctum middleware on the route.
        return true;
    }

    public function rules(): array
    {
        return [
            'latex_content'   => ['required', 'string', 'min:100'],
            'job_description' => ['required', 'string', 'min:50', 'max:10000'],
            'mode'            => ['sometimes', 'string', 'in:non-ai,grok,gemini'],
        ];
    }

    public function messages(): array
    {
        return [
            'latex_content.required'   => 'LaTeX resume content is required.',
            'latex_content.min'        => 'LaTeX resume must be at least 100 characters.',
            'job_description.required' => 'Job description is required.',
            'job_description.min'      => 'Job description must be at least 50 characters.',
            'job_description.max'      => 'Job description must not exceed 10,000 characters.',
            'mode.in'                  => 'Mode must be one of: non-ai, grok, gemini.',
        ];
    }

    /**
     * Sanitize inputs before validation.
     */
    protected function prepareForValidation(): void
    {
        if ($this->has('mode')) {
            $this->merge(['mode' => strtolower(trim($this->input('mode')))]);
        }

        if ($this->has('job_description')) {
            // Strip any HTML tags from JD
            $this->merge([
                'job_description' => strip_tags($this->input('job_description')),
            ]);
        }
    }
}